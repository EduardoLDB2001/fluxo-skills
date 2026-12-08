"""PRÉVIAS (a validar): materiais do aprofundamento, gerados do mesmo JSON da proposta.

  roteiro     [Roteiro Aprofundamento] {projeto}.md
  requisitos  [Requisitos] {projeto}.md
  mudancas    [Registro de mudanças] {projeto}.md   (compara dois JSONs: antes e depois da reunião)
  proposta    [Estrutura da proposta] {projeto}.md  (13 slides do playbook ligados ao markdown; nasce junto do protótipo)
  pipefy      [Registro Pipefy] {projeto}.md        (opcional: os 7 campos do playbook)
  calibracao  [Calibração] {projeto}.md             (estimativa da skill × coordenador × real)

Uso:
  python3 gerar_previas.py roteiro proposta.json [--saida PASTA]
  python3 gerar_previas.py requisitos proposta.json [--saida PASTA]
  python3 gerar_previas.py mudancas antes.json depois.json [--saida PASTA]

Nada aqui inventa conteúdo: só reorganiza o que está no JSON, separando o que o cliente confirmou do que é suposição.
Sem detalhe de equipe. Formato provisório (contrato de previa v0): não é lido por nenhuma outra skill.
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calcular_faixa as c  # noqa: E402
import qualificacao  # noqa: E402
import avanco  # noqa: E402
from gerar_md import nome_arquivo  # noqa: E402

AVISO = "> **Prévia (v0, a validar).** Gerada do mesmo JSON do dimensionamento. Nada aqui foi inventado; o que não está no JSON aparece como pergunta ou como [aberto]."


def _t(s): return str(s).strip()


def _fmt_semanas(r): return f"{c.fmt(r['otimista'])} / {c.fmt(r['provavel'])} / {c.fmt(r['conservador'])}"


def carregar(p): return json.load(open(p, encoding="utf8"))


def roteiro(d):
    q = d.get("qualificacao") or {}
    av = qualificacao.avaliar(d) if qualificacao.preenchida(d) else None
    ent_ = (d.get("dimensionamento") or {}).get("entrada")
    av_adv = avanco.calcular(d, ent_, c.calcular(ent_), "atencao", None, c.LACUNAS_TRANSCRICAO) if av and ent_ else None
    telas = (d.get("prototipo_briefing") or {}).get("telas") or []
    o = [f"# Roteiro do aprofundamento — {d['projeto']}", "", AVISO, "",
         "## Objetivo da reunião",
         "Mostrar o protótipo tela a tela, confirmar com o cliente que os fluxos representam o que ele precisa, fechar os requisitos técnicos que ainda são suposição e decidir o caminho: se o cliente gostar do protótipo, apresentar a proposta que já está pronta; se não, ajustar o protótipo e a proposta. Preço e prazo só entram depois de o cliente validar o protótipo; nunca se oferece desconto nesta reunião.", "",
         "## Antes da reunião",
         "- Abrir o protótipo e percorrer cada tela uma vez (`revisar_prototipo.py` já confere os cliques).",
         "- Confirmar quem do lado do cliente estará na sala; quem decide precisa ver o protótipo (ver ficha).",
         "- Ter em mãos as falas do cliente da seção abaixo."]
    o += ["", "## Contextualização (2 a 3 minutos)"]
    dor = q.get("problema") or (d.get("problema") or {}).get("dor")
    if dor: o.append(f"Recapitular o problema: {_t(dor)}")
    falas = [f for f in (q.get("falas") or []) if f.get("tema") in ("dor", "prioridade", "impacto", "requisito")][:5]
    if falas:
        o.append("")
        o.append("Palavras do cliente para ligar o protótipo ao problema:")
        for f in falas: o.append(f"- “{_t(f['fala'])}” — {f['quem']} ({f.get('origem', '')})")
    o += ["", "## Percurso tela a tela"]
    if telas:
        for i, t in enumerate(telas, 1):
            perfis = ", ".join(t.get("perfis") or [])
            ex = t.get("explicacao")
            obj = ex.get("objetivo") if isinstance(ex, dict) else ex
            o.append(f"{i}. **{t.get('titulo', t.get('id'))}** ({perfis}). Mostrar: {_t(obj or 'o fluxo desta tela')}")
            if isinstance(ex, dict):
                for r_ in (ex.get("regras") or [])[:3]: o.append(f"   - Regra a confirmar: {_t(r_)}")
            o.append("   - Perguntar: “Isso é o que você faz hoje? O que mudaria?”")
    else:
        o.append("Sem briefing de telas no JSON: gerar o protótipo antes (`gerar_prototipo.py`). [aberto]")
    pend = []
    pend += [f"Jornadas ainda a confirmar: {_t(k)} ({v})" for k, v in ((d.get('dimensionamento') or {}).get('entrada', {}).get('jornadas_a_confirmar') or {}).items() if v]
    pend += [_t(x) for x in d.get("pontos_abertos") or []]
    pend += [_t(x) for x in (d.get("dimensionamento") or {}).get("lacunas") or []]
    o += ["", "## O que confirmar com o cliente"]
    o += [f"- {x}" for x in pend] or ["- Nenhuma pendência no JSON."]
    if av:
        faltam = [x for x in av if x["status"] != "claro"]
        if faltam:
            o += ["", "## Ficha de qualificação: o que ainda não está claro", "Aproveitar a reunião para fechar, em conversa:"]
            for x in faltam: o.append(f"- {x['rotulo']} ({x['status']}): {x['pergunta']}")
    o += ["", "## Requisitos técnicos a validar (ver `[Requisitos]`)"]
    o += [f"- {m['nome']}: {'; '.join(m['detalhe'])}" for m in d.get("modulos_criticos") or []] or ["- Nenhum módulo crítico no JSON."]
    o += ["", "## Fechamento",
          "1. Recapitular com as palavras do cliente: o que foi validado, o que mudou, o que ficou em aberto.",
          "2. Perguntar de forma direta: “O protótipo representa o que você precisa?”",
          "", "### Se o cliente gostou do protótipo",
          "- Apresentar a proposta que já foi gerada junto do protótipo (estrutura em `[Estrutura da proposta]`). Antes, conferir [inferido, a validar com a liderança comercial]:",
          "  - a proposta foi revisada pelo coordenador (nenhuma proposta sai sem revisão);",
          "  - o decisor está na sala (sem decisor na reunião, não apresentar preço: marcar uma conversa com ele);",
          "  - a rota está definida pelo gerente com o coordenador (A, ou B com buffer no cronograma; em C, a proposta é de Análise de Requisitos);",
          "  - qualificação com 4 ou 5 verdes."]
    if av_adv:
        o.append(f"  - situação hoje: {av_adv['verdes']} verde(s), {len(av_adv['vermelhos'])} vermelho(s); rota sugerida {av_adv['rota']['codigo']} (provisória).")
    o += ["", "### Se o cliente não gostou ou pediu mudanças",
          "- Anotar o que mudaria, sem discutir preço. Pedir a nova transcrição ou as notas, ajustar o protótipo e a proposta (prévia `mudancas`) e marcar a segunda rodada.",
          "", "### Depois da reunião",
          "Rodar o dimensionamento de novo com o material novo, gerar o registro de mudanças (antes × depois) e, se houve venda, registrar a calibração (estimativa × real)."]
    return "\n".join(o) + "\n"


def requisitos(d):
    ent = (d.get("dimensionamento") or {}).get("entrada", {})
    r = c.calcular(ent)
    o = [f"# Requisitos técnicos — {d['projeto']}", "", AVISO,
         "Separa o que está no dimensionamento do que é suposição da skill. Ferramentas e serviços de CCE: **a confirmar**.", ""]
    if d.get("perfis", {}).get("tabela"):
        o += ["## Perfis de acesso", "| Perfil | Pode | Regra de acesso |", "|---|---|---|"]
        o += [f"| {' | '.join(_t(x).replace('|', '/') for x in row[:3])} |" for row in d["perfis"]["tabela"]]
    if d.get("fluxo"):
        o += ["", "## Jornadas e dados"]
        for f in d["fluxo"]:
            o.append(f"- **{_t(f['etapa'])}** ({f.get('quem', '')}). Dados: {f.get('dados', '—')}. Validações: {f.get('validacoes', '—')}.")
    if d.get("regras"):
        o += ["", "## Regras de negócio"] + [f"- {_t(x[0])} ({_t(x[1])})" if len(x) > 1 else f"- {_t(x[0])}" for x in d["regras"]]
    if d.get("modulos_criticos"):
        o += ["", "## Integrações e módulos críticos"] + [f"- **{m['nome']}**: {'; '.join(m['detalhe'])}" for m in d["modulos_criticos"]]
    if d.get("seguranca"):
        o += ["", "## Segurança, dados e rastreabilidade"] + [f"- {_t(x[0])}: {_t(x[1])}" for x in d["seguranca"]]
    o += ["", "## Requisitos não funcionais (dimensionados)",
          f"- Formato: {r.get('fator_formato_detalhe', '')}.",
          f"- Acesso: {ent.get('niveis_acesso', 'a confirmar')}; multiempresa: {ent.get('multitenancy', 'a confirmar')}.",
          f"- Offline: {ent.get('offline', 'a confirmar')}; volume alto: {'sim' if ent.get('volume_alto') else 'não'}; regra crítica: {'sim' if ent.get('rn_critica') else 'não'}.",
          f"- Publicação em lojas: {ent.get('lojas', 'a confirmar')}; infraestrutura do cliente: {'sim' if ent.get('deploy_infra_cliente') else 'não'}.",
          "- Desempenho, disponibilidade e backup: **[aberto]** (não discutidos no JSON)."]
    sup = (d.get("dimensionamento") or {}).get("suposicoes") or []
    o += ["", "## Suposições da skill (não são fatos do cliente)"] + ([f"- {_t(x)}" for x in sup] or ["- Nenhuma."])
    o += ["", "## A validar no aprofundamento"] + [f"- {_t(x)}" for x in (d.get("pontos_abertos") or []) + (d.get("duvidas_revisor") or [])]
    return "\n".join(o) + "\n"


SLIDES = [  # estrutura de proposta do playbook comercial de CCE (13 slides) -> onde cada slide encontra seu conteúdo no markdown
    ("Capa e agenda", "nome do projeto e do cliente (cabeçalho)"),
    ("Situação e desafios", "problema e indicadores da ficha de qualificação"),
    ("Voz do cliente", "falas do cliente da ficha (literais, com quem falou)"),
    ("Solução e visão geral", "visão geral e jornadas confirmadas"),
    ("Funcionalidades por fase (V1 e V2)", "roadmap e cronograma sprint a sprint"),
    ("Impacto e retorno", "impacto em números dito pelo cliente (sem prometer retorno)"),
    ("Cronograma", "faixa e cronograma sprint a sprint"),
    ("Metodologia", "sprints, entregas e revisões (texto padrão de CCE)"),
    ("Garantias", "garantia de 90 dias, escrita na proposta; não se aplica se o deploy ficar com o cliente"),
    ("Arquitetura e equipe", "stack provisória e equipe só por cargo e quantidade"),
    ("Quem somos e cases", "cases da Fluxo [aberto: biblioteca de cases ainda não existe]"),
    ("Investimento", "preço da seção Precificação: provável como base e conservador como teto; condições de pagamento [aberto]"),
    ("Próximos passos", "assinatura, imersão e data de início"),
]


def estrutura_proposta(d):
    ent = (d.get("dimensionamento") or {}).get("entrada")
    r = c.calcular(ent)
    av = avanco.calcular(d, ent, r, "atencao", None, c.LACUNAS_TRANSCRICAO) if qualificacao.preenchida(d) else None
    o = [f"# Estrutura da proposta — {d['projeto']}", "", AVISO,
         "Treze slides do playbook comercial de CCE, cada um ligado ao trecho do `[Dimensionamento CCE]` que o alimenta. A proposta nasce **junto do protótipo**: se o cliente gostar, ela já está pronta; se não, ajusta. Anexos (requisitos, cronograma detalhado) seguem em PDF.", "",
         "| # | Slide | De onde vem |", "|---|---|---|"]
    o += [f"| {i} | {n} | {f} |" for i, (n, f) in enumerate(SLIDES, 1)]
    o += ["", "## Regras do playbook para esta proposta",
          "- Nenhuma proposta sai sem a revisão do coordenador; o decisor precisa estar na reunião.",
          "- Preço provável é a base e o conservador é o teto. Nenhum desconto no Aprofundamento; desconto só com gatilho (à vista, assinatura até uma data, escopo reduzido).",
          "- Parcelas dentro do prazo do projeto. A garantia de 3 meses é praticada e precisa estar escrita."]
    if av:
        o += ["", "## Premissas a escrever (checklist técnico)"] + ([f"- {x}" for x in av["premissas"]] or ["- Nenhuma: todos os temas confirmados."])
        o += ["", f"## Rota sugerida (provisória): {av['rota']['codigo']} — {av['rota']['nome']}", av["rota"]["descricao"], f"_{av['rota']['aviso']}_"]
    return "\n".join(o) + "\n"


def registro_pipefy(d):
    q = d.get("qualificacao") or {}
    imp = q.get("impacto") or {}
    pr = q.get("prioridade") or {}
    falas = qualificacao.falas_cliente(d) if qualificacao.preenchida(d) else []
    dor = f"“{falas[0]['fala']}” — {falas[0].get('quem') or 'cliente'}" if falas else "[aberto] sem fala literal do cliente"
    pessoas = "; ".join(f"{x.get('nome_ou_cargo')} ({x.get('papel')})" for x in q.get("decisores") or []) or "[aberto]"
    o = [f"# Registro Pipefy (opcional) — {d['projeto']}", "", AVISO,
         "Os sete campos do playbook, prontos para copiar. Campo sem fonte no JSON fica **[aberto]**; nada é inventado.", "",
         f"1. **Dor principal (entre aspas) e tipo:** {dor}",
         f"2. **Indicador e impacto:** {_t(imp.get('descricao') or '[aberto]')}" + (f" · {imp['valor_mensal_reais']} por mês ({imp.get('origem', '')})" if imp.get("valor_mensal_reais") else ""),
         f"3. **Evento crítico:** {_t(pr.get('evento_critico') or '[aberto]')}" + (f" · prazo desejado: {_t(pr['prazo_desejado'])}" if pr.get("prazo_desejado") else ""),
         f"4. **Pessoas:** {pessoas}",
         f"5. **Investimento:** {_t((q.get('orcamento') or {}).get('faixa_declarada') or (q.get('orcamento') or {}).get('existe') or '[aberto]')}",
         "6. **Próximo passo:** [aberto: definir com o gerente]",
         "7. **Links:** transcrições e protótipo [aberto: colar os links]"]
    return "\n".join(o) + "\n"


def calibracao(d, real=None):
    ent = (d.get("dimensionamento") or {}).get("entrada")
    r = c.calcular(ent)
    o = [f"# Calibração (estimativa × real) — {d['projeto']}", "", AVISO,
         "Serve para ajustar os pesos da régua com o tempo. Preencher depois da entrega.", "",
         "| Fonte | Semanas |", "|---|---|",
         f"| Skill (otimista / provável / conservador) | {_fmt_semanas(r)} |",
         "| Coordenador (estimativa dele) | [aberto: preencher] |",
         f"| Real (entregue) | {real if real is not None else '[aberto: preencher]'} |",
         "", "Notas do gerente sobre o que a skill errou ou acertou: [aberto]"]
    return "\n".join(o) + "\n"


def _chaves(d):
    return {
        "Jornadas": {_t(f["etapa"]) for f in d.get("fluxo") or []},
        "Regras": {_t(x[0]) for x in d.get("regras") or []},
        "Módulos": {m["nome"] for m in d.get("modulos_criticos") or []},
        "Roadmap": {f"{_t(x[0])}: {_t(x[1])}" for x in d.get("roadmap") or []},
        "Perfis": {_t(x[0]) for x in (d.get("perfis") or {}).get("tabela") or []},
        "Telas": {t.get("titulo", t.get("id")) for t in (d.get("prototipo_briefing") or {}).get("telas") or []},
    }


def mudancas(a, b):
    ra, rb = c.calcular(a["dimensionamento"]["entrada"]), c.calcular(b["dimensionamento"]["entrada"])
    ka, kb = _chaves(a), _chaves(b)
    o = [f"# Registro de mudanças — {b['projeto']}", "", AVISO, "",
         "Compara o dimensionamento **antes** e **depois** do aprofundamento.", "",
         "## Faixa de semanas (otimista / provável / conservador)",
         f"- Antes: {_fmt_semanas(ra)}", f"- Depois: {_fmt_semanas(rb)}",
         f"- Variação do provável: {'+' if rb['provavel'] >= ra['provavel'] else '-'}{c.fmt(abs(rb['provavel'] - ra['provavel']))} semanas", ""]
    if qualificacao.preenchida(a) and qualificacao.preenchida(b):
        sa = avanco.calcular(a, a["dimensionamento"]["entrada"], ra, "atencao", ra["provavel"], c.LACUNAS_TRANSCRICAO)
        sb = avanco.calcular(b, b["dimensionamento"]["entrada"], rb, "atencao", rb["provavel"], c.LACUNAS_TRANSCRICAO)
        ab = sum(1 for l in sa["checklist"] if l["status"] == "aberto"), sum(1 for l in sb["checklist"] if l["status"] == "aberto")
        o += ["## Qualificação e checklist técnico",
              f"- Semáforo antes: {sa['verdes']} verdes, {len(sa['vermelhos'])} vermelhos · depois: {sb['verdes']} verdes, {len(sb['vermelhos'])} vermelhos",
              f"- Temas do checklist técnico em aberto: antes {ab[0]} · depois {ab[1]}",
              f"- Rota sugerida: antes {sa['rota']['codigo']} · depois {sb['rota']['codigo']} (decisão final do gerente e do coordenador)", ""]
    mudou = False
    for nome in ka:
        novos, saiu = sorted(kb[nome] - ka[nome]), sorted(ka[nome] - kb[nome])
        if novos or saiu:
            mudou = True
            o.append(f"## {nome}")
            o += [f"- ➕ {x}" for x in novos] + [f"- ➖ {x}" for x in saiu]
            o.append("")
    if not mudou: o += ["Nenhuma mudança em jornadas, regras, módulos, roadmap, perfis ou telas.", ""]
    o += ["## Para quem revisa", "Cada mudança acima precisa de uma origem na transcrição do aprofundamento. Mudança sem origem volta como pergunta. Preço: rodar `gerar_md.py` nas duas versões e comparar."]
    return "\n".join(o) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tipo", choices=["roteiro", "requisitos", "mudancas", "proposta", "pipefy", "calibracao"])
    ap.add_argument("arquivos", nargs="+")
    ap.add_argument("--saida", default=".")
    a = ap.parse_args()
    d = carregar(a.arquivos[0])
    if a.tipo == "mudancas":
        if len(a.arquivos) != 2: sys.exit("mudancas pede dois JSONs: antes e depois")
        texto, rot, base = mudancas(d, carregar(a.arquivos[1])), "Registro de mudanças", carregar(a.arquivos[1])["projeto"]
    elif a.tipo == "proposta":
        texto, rot, base = estrutura_proposta(d), "Estrutura da proposta", d["projeto"]
    elif a.tipo == "pipefy":
        texto, rot, base = registro_pipefy(d), "Registro Pipefy", d["projeto"]
    elif a.tipo == "calibracao":
        texto, rot, base = calibracao(d), "Calibração", d["projeto"]
    elif a.tipo == "roteiro":
        texto, rot, base = roteiro(d), "Roteiro Aprofundamento", d["projeto"]
    else:
        texto, rot, base = requisitos(d), "Requisitos", d["projeto"]
    nome = f"[{rot}] {nome_arquivo(base).split('] ', 1)[-1]}"
    os.makedirs(a.saida, exist_ok=True)
    caminho = os.path.join(a.saida, nome)
    open(caminho, "w", encoding="utf8").write(texto)
    print("Gerado:", caminho)


if __name__ == "__main__":
    main()
