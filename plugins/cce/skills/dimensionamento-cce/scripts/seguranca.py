"""Score de segurança do dimensionamento e decisão de avanço.

Mede quanto do dimensionamento está apoiado no que o cliente disse (e não em suposição da skill). Score baixo pede mais uma reunião
de diagnóstico e soma margem de prazo e de preço, apontando as pontas soltas que tiram segurança. Pesos, faixas e margens ficam em
`seguranca.json` e são PROVISÓRIOS ([aberto] validar com Augusto e Frank). O score nunca muda a faixa da régua: aparece ao lado dela.
"""
import json
import math
import os

import qualificacao

CFG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "seguranca.json")
ROTULO = {"alto": "alta", "medio": "média", "baixo": "baixa"}


def carregar(caminho=None):
    return json.load(open(caminho or CFG, encoding="utf8"))


def faixa_do_score(pontos, cfg):
    f = cfg["faixas"]
    return "alto" if pontos >= f["alto"] else "medio" if pontos >= f["medio"] else "baixo"


def calcular(d, entrada, r, status, venda, preco_total=None, nomes_lacunas=None, cfg=None):
    """Devolve o score, as pontas soltas, as margens e a decisão de avanço. `nomes_lacunas`: rótulos legíveis das lacunas na conta."""
    cfg = cfg or carregar()
    pen = cfg["penalidades"]
    itens = []  # (pontos, texto da ponta solta, tipo)

    def somar(pontos, texto, tipo):
        if pontos:
            itens.append((pontos, texto, tipo))

    if len(d.get("cabecalho", {}).get("transcricoes", [])) < 2:
        somar(pen["uma_reuniao"], "Só houve uma reunião com o cliente: o escopo ainda não foi validado por ele.", "reuniao")
    if entrada.get("demanda_pouco_detalhada"):
        somar(pen["demanda_pouco_detalhada"], "A demanda está pouco detalhada: prazo e escopo podem mudar quando ela for detalhada.", "demanda")
    lac = list(r.get("lacunas_na_conta", []))
    if lac:
        nomes = ", ".join((nomes_lacunas or {}).get(k, k) for k in lac)
        somar(min(pen["lacuna_na_conta"] * len(lac), pen["lacuna_teto"]),
              f"Entrou na conta com o valor mais pesado, por falta de resposta do cliente: {nomes}.", "lacuna")
    ac = (r.get("a_confirmar") or {}).get("jornadas", 0)
    if ac:
        somar(min(pen["jornada_a_confirmar"] * ac, pen["jornada_teto"]),
              f"{ac} {'jornada sem citação' if ac == 1 else 'jornadas sem citação'} do cliente ficou fora da conta e pode somar prazo.", "jornada")
    sem_doc = [i for i in entrada.get("integracoes", []) if i in ("uni_sem_doc", "bi_sem_doc")]
    if sem_doc:
        somar(min(pen["integracao_sem_doc"] * len(sem_doc), pen["integracao_teto"]),
              f"{len(sem_doc)} {'integração' if len(sem_doc) == 1 else 'integrações'} sem documentação do outro sistema.", "integracao")
    if entrada.get("atipico"):
        somar(pen["atipico"], "Projeto atípico, sem sistema de referência para comparar.", "atipico")
    if r.get("paradas"):
        somar(min(pen["parada_f0"] * len(r["paradas"]), pen["parada_teto"]),
              f"{len(r['paradas'])} {'critério de parada' if len(r['paradas']) == 1 else 'critérios de parada'} no F0: precisa do revisor antes de vender.", "parada")
    perguntas = [a for a in d.get("pontos_abertos", []) if isinstance(a, dict) and a.get("muda_escopo")]
    if perguntas:
        somar(min(pen["pergunta_que_muda_escopo"] * len(perguntas), pen["pergunta_teto"]),
              f"{len(perguntas)} {'pergunta' if len(perguntas) == 1 else 'perguntas'} ao cliente que {'muda' if len(perguntas) == 1 else 'mudam'} escopo, prazo ou preço.", "pergunta")

    criterios = qualificacao.avaliar(d)
    if qualificacao.preenchida(d):
        for c in criterios:
            if c["status"] == "ausente":
                somar(pen["criterio_ausente"], f"{c['rotulo']}: não discutido na reunião.", "criterio")
            elif c["status"] == "parcial":
                somar(pen["criterio_parcial"], f"{c['rotulo']}: parcial ({c['evidencia']}).", "criterio")
    else:
        somar(pen["ficha_nao_preenchida"], "A ficha de qualificação (problema, impacto, prioridade, decisores, orçamento) não foi preenchida.", "ficha")

    pontos = max(0, cfg["base"] - sum(p for p, _, _ in itens))
    faixa = faixa_do_score(pontos, cfg)
    m = cfg["margens"][faixa]
    extra_sem = math.ceil(venda * m["prazo"] - 1e-9) if venda else 0
    essenciais_ausentes = [c["rotulo"] for c in criterios if c["chave"] in cfg["criterios_essenciais"] and c["status"] == "ausente"] \
        if qualificacao.preenchida(d) else []
    recomendada = pontos < cfg["reuniao_extra_recomendada_abaixo_de"] or bool(essenciais_ausentes)
    if status == "rejeitado":
        decisao = "encerrar"
    elif status == "parado":
        decisao = "consultar_revisor"
    elif recomendada:
        decisao = "nova_reuniao"
    else:
        decisao = "avancar_prototipo"
    perguntas_reuniao = [c["pergunta"] for c in criterios if c["status"] != "claro"] if qualificacao.preenchida(d) else []
    perguntas_reuniao += [f"Confirmar: {(nomes_lacunas or {}).get(k, k)}." for k in lac]
    if decisao == "avancar_prototipo" and not qualificacao.preenchida(d):
        decisao = "completar_ficha"
    perfil_inovacao = d.get("perfil_projeto") == "inovacao"
    validada = bool((d.get("qualificacao") or {}).get("demanda_validada"))
    return {
        "pontos": pontos, "faixa": faixa, "rotulo": ROTULO[faixa],
        "pontas_soltas": [t for _, t, _ in sorted(itens, key=lambda x: -x[0])],
        "penalidades": [(p, t, tipo) for p, t, tipo in itens],
        "margem_prazo": m["prazo"], "margem_preco": m["preco"], "semanas_extra": extra_sem,
        "venda_com_margem": (venda + extra_sem) if venda else None,
        "preco_com_margem": (preco_total * (1 + m["preco"])) if preco_total else None,
        "reuniao_extra": "recomendada" if recomendada else ("opcional" if faixa == "medio" else "nao"),
        "essenciais_ausentes": essenciais_ausentes,
        "decisao": decisao,
        "perguntas_reuniao": perguntas_reuniao,
        "criterios": criterios,
        "sugestao_pro": bool(perfil_inovacao and not validada),
    }
