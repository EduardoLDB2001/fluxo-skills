"""Ficha de qualificação: o que o cliente disse sobre problema, impacto, prioridade, decisores e orçamento.

Lê o bloco opcional `qualificacao` do JSON (esquema em saida-proposta-md.md) e devolve a situação de cada critério:
claro, parcial ou ausente. Alimenta o score de segurança (seguranca.py) e a decisão de avanço. Não inventa nada:
critério sem fala do cliente fica "ausente" e vira pergunta para a próxima reunião.
"""

CRITERIOS = [
    ("problema", "Problema que dói", "Qual é o problema, nas palavras do cliente",
     "Qual é o problema que mais atrapalha hoje? Pode contar um caso recente?"),
    ("impacto", "Impacto em números", "Quanto o problema custa ou quanto a solução pode render",
     "Quanto você estima que esse problema custa por mês, em tempo, retrabalho ou vendas perdidas?"),
    ("prioridade", "Prioridade e evento crítico", "Por que agora; prazo, meta ou mudança que força a decisão",
     "O que faz esse tema ser importante agora? Existe alguma data ou meta que force a decisão?"),
    ("decisores", "Quem decide", "Quem patrocina, usa, influencia e aprova",
     "Quem mais participa da decisão de contratar e precisa ver o protótipo?"),
    ("orcamento", "Orçamento", "Se existe verba prevista e como é aprovada",
     "Já existe verba prevista para isso, ou como costuma ser a aprovação de um investimento assim?"),
]
ICONE = {"claro": "✅ claro", "parcial": "🟡 parcial", "ausente": "⚪ não discutido"}
ICONE_COR = {"verde": "🟢 verde", "amarelo": "🟡 amarelo", "vermelho": "🔴 vermelho"}
PAPEIS_DECISAO = {"decisor", "patrocinador"}
PAPEL_TXT = {"decisor": "decide", "patrocinador": "patrocina", "usuario": "usa", "influenciador": "influencia", "a_confirmar": "papel a confirmar"}
NIVEL_TXT = {"alta": "alta", "media": "média", "baixa": "baixa"}


def _txt(x):
    return isinstance(x, str) and x.strip() != ""


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def preenchida(d):
    return bool(d.get("qualificacao"))


def avaliar(d):
    """Lista de {chave, rotulo, status, evidencia, pergunta} na ordem de CRITERIOS."""
    q = d.get("qualificacao") or {}
    falas = [f for f in q.get("falas", []) if isinstance(f, dict) and _txt(f.get("fala"))]
    res = {}

    # problema
    if _txt(q.get("problema")) and any(f.get("tema") in ("dor", "problema") for f in falas):
        res["problema"] = ("claro", q["problema"])
    elif _txt(q.get("problema")):
        res["problema"] = ("parcial", q["problema"] + " (sem fala literal do cliente)")
    else:
        res["problema"] = ("ausente", "")

    # impacto
    imp = q.get("impacto") or {}
    inds = [i for i in q.get("indicadores", []) if isinstance(i, dict) and _txt(i.get("nome"))]
    if _num(imp.get("valor_mensal_reais")) and _txt(imp.get("origem")):
        res["impacto"] = ("claro", f"{_txt(imp.get('descricao')) and imp['descricao'] or 'impacto'}: cerca de R$ {imp['valor_mensal_reais']:,.0f} por mês".replace(",", "."))
    elif _txt(imp.get("metrica")) and _txt(imp.get("origem")):
        res["impacto"] = ("claro", f"{_txt(imp.get('descricao')) and imp['descricao'] or 'impacto'}: {imp['metrica']}")
    elif _txt(imp.get("descricao")) or inds:
        partes = [imp["descricao"]] if _txt(imp.get("descricao")) else []
        partes += [f"{i['nome']}: hoje {i.get('hoje') or '?'}" + (f", meta {i['meta']}" if i.get("meta") else "") for i in inds]
        res["impacto"] = ("parcial", "; ".join(partes) + " (sem valor em reais)")
    else:
        res["impacto"] = ("ausente", "")

    # prioridade
    pr = q.get("prioridade") or {}
    if pr.get("nivel") in ("alta", "media", "baixa") and _txt(pr.get("evento_critico")):
        res["prioridade"] = ("claro", f"prioridade {NIVEL_TXT[pr['nivel']]}; evento crítico: {pr['evento_critico']}")
    elif pr.get("nivel") in ("alta", "media", "baixa") or _txt(pr.get("prazo_desejado")):
        res["prioridade"] = ("parcial", f"prioridade {NIVEL_TXT.get(pr.get('nivel'), 'não dita')}; sem evento crítico que force a data")
    else:
        res["prioridade"] = ("ausente", "")

    # decisores
    dec = [x for x in q.get("decisores", []) if isinstance(x, dict) and _txt(x.get("nome_ou_cargo"))]
    quem = "; ".join(f"{x['nome_ou_cargo']}: {PAPEL_TXT.get(x.get('papel'), 'papel não dito')}" for x in dec)
    if any(x.get("papel") in PAPEIS_DECISAO for x in dec):
        res["decisores"] = ("claro", quem)
    elif dec:
        res["decisores"] = ("parcial", quem + "; falta saber quem aprova")
    else:
        res["decisores"] = ("ausente", "")

    # orçamento
    orc = q.get("orcamento") or {}
    if orc.get("existe") in ("sim", "nao"):
        res["orcamento"] = ("claro", ("há verba prevista" if orc["existe"] == "sim" else "sem verba prevista") +
                            (f"; {orc['faixa_declarada']}" if _txt(orc.get("faixa_declarada")) else ""))
    elif orc.get("existe") == "parcial":
        res["orcamento"] = ("parcial", orc.get("faixa_declarada") or "falou de verba sem detalhar")
    else:
        res["orcamento"] = ("ausente", "")

    cores = _cores(q, res)
    return [{"chave": c, "rotulo": r, "descricao": ds, "status": res[c][0], "evidencia": res[c][1], "pergunta": p, "cor": cores[c]}
            for c, r, ds, p in CRITERIOS]


def _cores(q, res):
    """Semáforo do playbook comercial (scorecard). Não discutido = amarelo (decisão de Eduardo, 08/12); vermelho só com fala explícita:
    `problema_nivel: so_curiosidade`, `impacto.irrelevante`, prioridade baixa sem evento crítico, `decisores_desconhecidos`, `orcamento.existe: faixa_rejeitada`."""
    imp, pr, orc = q.get("impacto") or {}, q.get("prioridade") or {}, q.get("orcamento") or {}
    cor = {}
    cor["problema"] = "vermelho" if q.get("problema_nivel") == "so_curiosidade" else ("verde" if res["problema"][0] == "claro" else "amarelo")
    cor["impacto"] = "vermelho" if imp.get("irrelevante") is True else ("verde" if res["impacto"][0] == "claro" else "amarelo")
    if pr.get("nivel") == "baixa" and not _txt(pr.get("evento_critico")):
        cor["prioridade"] = "vermelho"
    else:
        cor["prioridade"] = "verde" if res["prioridade"][0] == "claro" and _txt(pr.get("prazo_desejado")) else "amarelo"
    if q.get("decisores_desconhecidos") is True:
        cor["decisores"] = "vermelho"
    else:
        cor["decisores"] = "verde" if res["decisores"][0] == "claro" and q.get("decisor_participa") is True else "amarelo"
    if orc.get("existe") == "faixa_rejeitada":
        cor["orcamento"] = "vermelho"
    else:
        cor["orcamento"] = "verde" if orc.get("existe") == "sim" or orc.get("faixa_aceita") is True else "amarelo"
    return cor


def falas_cliente(d):
    q = d.get("qualificacao") or {}
    return [f for f in q.get("falas", []) if isinstance(f, dict) and _txt(f.get("fala"))]
