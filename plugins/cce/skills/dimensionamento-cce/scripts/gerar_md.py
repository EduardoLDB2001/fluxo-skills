"""Gera o markdown do dimensionamento de CCE (insumo da skill de proposta e do protótipo).

Uso:
    python gerar_md.py entrada.json [--saida PASTA] [--config precificacao.json]
    python gerar_md.py ../exemplos/ficticio-petagenda-proposta.md --saida /tmp/saida

A entrada é um JSON (ou o primeiro bloco ```json de um .md) com o bloco
`dimensionamento.entrada` (a mesma entrada de calcular_faixa.py) e, opcionalmente,
as seções de texto da proposta (ver saida-proposta-md.md).

O que o script decide, e o modelo NÃO pode sobrescrever:
  - a faixa de semanas (calcular_faixa.calcular);
  - o status: o script calcula e o JSON só pode piorá-lo (parado > atenção > pronto);
  - o preço, calculado das fases (não de rótulos de sprint) e SÓ quando o projeto não está parado.

Saída: "[Dimensionamento CCE] {projeto}.md" e, no terminal, status, faixa e preço.
"""

import argparse
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import proximos_passos  # noqa: E402
import qualificacao  # noqa: E402
import avanco  # noqa: E402
from calcular_faixa import EntradaInvalida, F0_REJEICOES, LACUNAS_TRANSCRICAO, SEMANAS_POR_SPRINT, calcular, fmt, ler_entrada, parte_lacunas, semanas, sprints  # noqa: E402

ORDEM = {"pronto": 0, "atencao": 1, "preliminar": 1, "parado": 2}
STATUS = {
    "pronto": "✅ Pronto para proposta",
    "atencao": "⚠️ Precisa de revisão do revisor de CCE",
    "parado": "🚩 Parado no F0: não vender antes de o revisor de CCE responder",
}
FASE_TIPO = {"F1": "imersao", "F2": "desenvolvimento", "F3": "desenvolvimento",
             "F4": "testes", "F5": "deploy", "F6": "publicacao"}


def reais(v):
    return "R$ " + f"{v:,.0f}".replace(",", ".")


def celula(x):
    return str(x).replace("|", "\\|").replace("\n", " ").strip()


def tabela(cab, linhas):
    out = ["| " + " | ".join(cab) + " |", "|" + "|".join("---" for _ in cab) + "|"]
    for l in linhas:
        l = list(l) + [""] * (len(cab) - len(l))
        out.append("| " + " | ".join(celula(c) for c in l[:len(cab)]) + " |")
    return "\n".join(out)


def lista(itens):
    return "\n".join(f"- {i}" for i in itens)


def nome_arquivo(projeto):
    limpo = re.sub(r'[\\/:*?"<>|]+', "-", projeto).strip(" .") or "Projeto"
    return f"[Dimensionamento CCE] {limpo}.md"


CAMINHO_REJEICAO = {
    "stack_exigida_fora_da_lista": (
        "Tecnologia exigida pelo cliente",
        "Fora da stack padrão de CCE (lista **[aberto]**, ver `fatores/F0-viabilidade.md`).",
        "O cliente aceitar a stack padrão de CCE, ou o revisor de CCE aprovar a exceção por escrito."),
    "sla_ou_sustentacao": (
        "SLA, suporte 24/7 ou sustentação além da garantia",
        "A CCE oferece garantia de 90 dias após a entrega; SLA e sustentação contínua não fazem parte do projeto.",
        "O cliente aceitar a garantia de 90 dias. A sustentação pode ser **vendida à parte, como manutenção** (escopo e preço próprios, fora deste dimensionamento)."),
}


def nome_arquivo_rejeicao(projeto):
    limpo = re.sub(r'[\\/:*?"<>|]+', "-", projeto).strip(" .") or "Projeto"
    return f"[Rejeição CCE] {limpo}.md"


def montar_rejeicao(d, entrada, r):
    """Documento da rejeição no F0: critério, citação, o que mudaria a resposta e o texto para o gerente."""
    projeto = d.get("projeto", entrada.get("projeto", "Projeto"))
    f0 = entrada["f0"]
    cit = d.get("f0_citacoes", {}) or {}
    s = [f"# Rejeição no F0 — {projeto}", "",
         "**Status:** 🚫 Rejeitado no F0. Não há dimensionamento nem preço.", "",
         "**Registro** · Documento gerado para o gerente poder explicar a decisão ao cliente e para o revisor de CCE poder auditá-la. "
         "Os critérios do F0 são a primeira versão da reunião de 01/12/2026 e podem mudar (`fatores/F0-viabilidade.md`).", ""]
    s.append("## 1. Motivo")
    s.append("")
    campos = [c for c in F0_REJEICOES if f0.get(c)]
    linhas = []
    for c in campos:
        titulo, porque, mudar = CAMINHO_REJEICAO.get(c, (F0_REJEICOES[c], "", ""))
        linhas.append([titulo, porque, cit.get(c, "_sem citação informada: pedir ao gerente o trecho da reunião_"), mudar])
    s.append(tabela(["Critério", "Por que a CCE não faz", "O que o cliente disse", "O que mudaria a resposta"], linhas))
    s.extend(["", "## 2. Outros sinais encontrados", ""])
    outros = r.get("paradas") or []
    s.append(lista(outros) if outros else "Nenhum outro critério do F0 foi marcado.")
    s.extend(["", "## 3. Caminhos", ""])
    s.append("1. **Reabrir a conversa com o cliente** pelo que mudaria a resposta (tabela acima). Se o cliente aceitar, rodar o dimensionamento de novo.")
    if "sla_ou_sustentacao" in campos:
        s.append("2. **Vender a sustentação como manutenção**, à parte. O escopo e o preço dela ainda **[aberto]**: não estão neste documento.")
    s.append(f"{3 if 'sla_ou_sustentacao' in campos else 2}. **Exceção:** só o revisor de CCE autoriza, por escrito. A skill não decide exceção.")
    s.extend(["", "## 4. Mensagem para o revisor de CCE", "",
              f"> Rejeitei **{projeto}** no F0 por: " + "; ".join(F0_REJEICOES[c].rstrip(".") for c in campos) +
              ". Se algo aqui deveria ser exceção, me diga qual e eu refaço o dimensionamento.", ""])
    s.extend(["## 5. Texto sugerido para o cliente (rascunho do gerente)", "",
              "> Obrigado pela conversa. Para este projeto, o formato que a CCE entrega não cobre "
              + " nem ".join(CAMINHO_REJEICAO.get(c, (F0_REJEICOES[c],))[0].lower() for c in campos) +
              ". Podemos retomar se esse ponto puder mudar"
              + (", e podemos tratar a sustentação como um serviço de manutenção à parte" if "sla_ou_sustentacao" in campos else "")
              + ".", "",
              "_Rascunho para o gerente editar; não prometer prazo, valor nem exceção._", ""])
    versao = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "VERSION"), encoding="utf8").read().strip()
    s.extend([f"_Skill de dimensionamento CCE v{versao}._", ""])
    return "\n".join(s)


def calcular_status(d, entrada, r):
    """Status mínimo pelo que o script sabe; o JSON só pode piorar."""
    motivos = []
    calc = "pronto"
    if r["paradas"]:
        calc = "parado"
        motivos.append("critério de parada no F0")
    else:
        if entrada.get("demanda_pouco_detalhada"):
            calc = "atencao"
            motivos.append("demanda pouco detalhada (alerta de discovery ou assessment)")
        if len(d.get("cabecalho", {}).get("transcricoes", [])) < 2:
            calc = max(calc, "atencao", key=ORDEM.get)
            motivos.append("estimativa preliminar: faltam as duas reuniões")
        if r["lacunas_na_conta"]:
            calc = max(calc, "atencao", key=ORDEM.get)
            motivos.append("há lacunas que mexem na venda")
    declarado = d.get("status", "atencao")
    final = max(calc, declarado, key=lambda s: ORDEM.get(s, 1))
    final = "atencao" if final == "preliminar" else final
    return final, motivos


def equipe(cfg, tipo):
    """Composição só por cargo e quantidade, sem nomes: '1 gerente + 2 dev'."""
    return " + ".join(f"{q} {p}" for p, q in cfg["composicao_por_fase"][tipo].items())


def precificar(r, venda, cfg, porte=None):
    """Preço por semana: semanas centrais de cada fase × valor da semana (cheia ou tranquila) + margem por porte do cliente.
    `subtotal` é o preço-base; `total` é o preço sugerido (base + ponto médio da margem do porte; sem porte, igual à base)."""
    linhas, total_sem, base = [], 0.0, 0.0

    def valor_semana(tipo):
        return cfg["valor_semana"][cfg["tipo_semana_por_fase"][tipo]]

    for nome, (_, central, _) in r["fases"].items():
        tipo = FASE_TIPO[nome.split()[0]]
        if nome.startswith("F5") and r["deploy_pelo_cliente"]:
            central = 0
        if not central:
            continue
        valor = central * valor_semana(tipo)
        linhas.append((nome, tipo, central, valor_semana(tipo), valor))
        total_sem += central
        base += valor
    resto = venda - total_sem
    if resto > 1e-9:  # arredondamento do provável para sprints inteiras
        linhas.append(("Arredondamento para sprint inteira", "desenvolvimento", resto, valor_semana("desenvolvimento"), resto * valor_semana("desenvolvimento")))
        base += resto * valor_semana("desenvolvimento")
    assumido = porte not in cfg["margem_por_porte"]
    if assumido:
        porte = cfg["porte_padrao"]  # sem porte claro, vale o médio
    mn, mx = cfg["margem_por_porte"][porte]
    meio = (mn + mx) / 2
    return {"linhas": linhas, "subtotal": base, "porte": porte, "porte_assumido": assumido, "margem": (mn, mx),
            "total_min": base * (1 + mn), "total_max": base * (1 + mx), "total": base * (1 + meio), "valor_semana": cfg["valor_semana"]}


def conferencia_preco(total, semanas_venda, cfg):
    """Compara o preço com o padrão de preços já praticado por CCE (R$ por dia útil e faixa de contratos)."""
    ref = cfg.get("referencia_mercado_fluxo")
    dias = semanas_venda * cfg["dias_uteis_por_semana"]
    if not ref or not dias:
        return ""
    por_dia = total / dias
    lo, hi = ref["reais_por_dia_util"]
    clo, chi = ref["contrato_desenvolvimento_reais"]
    if por_dia < lo:
        leitura = "**abaixo** do padrão"
    elif por_dia > hi:
        leitura = "**acima** do padrão"
    else:
        leitura = "**dentro** do padrão"
    linha = (f"\n\n**Conferência com o padrão de preços de CCE:** {reais(por_dia)} por dia útil, {leitura} "
             f"(contratos recentes: {reais(lo)} a {reais(hi)} por dia útil; contratos de desenvolvimento de {reais(clo)} a {reais(chi)}). "
             "Referência de uma amostra pequena de contratos; o revisor de CCE confirma.")
    if por_dia < lo:
        linha += (" O preço calculado não inclui design e usa uma equipe menor do que a dos projetos anteriores; "
                  "antes de enviar ao cliente, conferir com o revisor se a diferença é intencional.")
    elif por_dia > hi:
        linha += (" A referência vem de uma amostra anterior de contratos; o preço por semana definido em 08/12/2026 pode estar acima dela de propósito. "
                  "Confirmar com o revisor.")
    if total > chi:
        linha += " O total passa do maior contrato da amostra; vale confirmar o escopo com o revisor."
    return linha


CONTRATO = "2"  # versão do contrato do markdown (contrato-md.md). Mudou título de seção ou significado de campo: subir.
DECISAO = {
    "avancar_prototipo": "Avançar para o protótipo: quatro ou cinco verdes e nenhum vermelho. Marcar o Aprofundamento em 2 a 3 dias úteis, com os decisores.",
    "conversa_decisor": "Fazer mais uma conversa curta com o decisor antes de prototipar (vermelho em Decisão).",
    "conversa_orcamento": "Fazer mais uma conversa curta para alinhar orçamento antes de prototipar (vermelho em Investimento).",
    "nova_conversa": "Fazer mais uma conversa para fechar os critérios que não estão verdes, antes de investir no protótipo.",
    "encerrar_porta_aberta": "Encerrar de forma consultiva, com a porta aberta, e registrar o motivo (dois ou mais vermelhos).",
    "completar_ficha": "Antes de decidir, preencher a ficha de qualificação com o que o cliente disse (problema, impacto, prioridade, decisores e orçamento).",
    "consultar_revisor": "Levar ao revisor de CCE antes de qualquer protótipo ou preço: o projeto está parado em critério de parada.",
    "encerrar": "Encerrar a oportunidade de forma amigável, deixando a porta aberta (ver o documento de rejeição).",
}


def linha_avanco(av):
    t = f"**Scorecard de qualificação:** {av['verdes']} verde(s), {av['amarelos']} amarelo(s), {len(av['vermelhos'])} vermelho(s)."
    if av["reuniao_extra"]:
        t += " **Mais uma conversa antes do protótipo: recomendada.**"
    t += f" **Rota sugerida: {av['rota']['codigo']} ({av['rota']['nome']}), provisória.**"
    return t


def bloco_ficha(d, av):
    if not qualificacao.preenchida(d):
        return ""
    linhas = [[c["rotulo"], qualificacao.ICONE_COR[c["cor"]], c["evidencia"] or "não discutido (conta como amarelo)"] for c in (av["criterios"] if av else qualificacao.avaliar(d))]
    partes = [tabela(["O que precisamos saber", "Semáforo", "O que o cliente disse"], linhas)]
    falas = qualificacao.falas_cliente(d)
    if falas:
        partes.append("**Falas do cliente** (para recapitular com as palavras dele no Aprofundamento):\n" +
                      lista(f"“{f['fala']}” — {f.get('quem') or 'cliente'}" + (f" ({f['origem']})" if f.get("origem") else "") for f in falas))
    return "\n\n".join(partes)


def bloco_avanco(av):
    partes = [f"**Semáforo:** {av['verdes']} verde(s), {av['amarelos']} amarelo(s), {len(av['vermelhos'])} vermelho(s). "
              "Regra do playbook comercial de CCE: quatro ou cinco verdes e nenhum vermelho avança; vermelho em Decisão ou Investimento pede mais uma "
              "conversa curta; dois ou mais vermelhos encerram com a porta aberta. Critério não discutido conta como amarelo. O semáforo não muda a faixa de semanas nem o preço."]
    if av["pontas_soltas"]:
        partes.append("**Pontas soltas que tiram segurança:**\n" + lista(av["pontas_soltas"]))
    else:
        partes.append("**Pontas soltas:** nenhuma.")
    if av["reuniao_extra"]:
        partes.append("**Perguntas para a próxima conversa:**\n" + lista(av["perguntas_reuniao"] or ["Rever com o cliente os pontos acima."]))
    nota = " (o playbook não cobre este caso; tratado como mais uma conversa [inferido])" if av["regra_nao_coberta"] else ""
    partes.append(f"**Decisão de avanço** (recomendação; quem decide é o gerente): {DECISAO[av['decisao']]}{nota} Motivo: {av['motivo']}")
    ro = av["rota"]
    partes.append(f"**Rota sugerida (provisória): {ro['codigo']} — {ro['nome']}.** {ro['descricao']} Por quê: {'; '.join(ro['motivos'])}. {ro['nota']}\n\n_{ro['aviso']}_")
    if av["sugestao_pro"]:
        partes.append("**Sugestão (opcional, nunca imposição):** como é um produto novo para o mercado e ninguém validou ainda se o público pagaria por ele, "
                      "vale conversar com PRO (a confirmar) sobre um discovery curto de validação de demanda e disposição a pagar, antes ou junto do protótipo.")
    return "\n\n".join(partes)


def bloco_checklist(av):
    from checklist import ICONE
    linhas = [[l["tema"], ICONE[l["status"]], l["nota"] or l["confirmar"], l["por_que"]] for l in av["checklist"]]
    partes = ["Pré-preenchido com o que as reuniões já disseram. Levar ao Aprofundamento só os itens em aberto que se aplicam ao projeto.",
              tabela(["Tema", "Situação", "O que já sabemos ou falta confirmar", "Por que mexe em prazo e preço"], linhas)]
    if av["premissas"]:
        partes.append("**Premissas a escrever na proposta enquanto não houver resposta:**\n" + lista(av["premissas"]))
    return "\n\n".join(partes)


def montar(d, r, entrada, status, motivos, preco, cfg, sdim=None):  # sdim = resultado de avanco.calcular
    cab = d.get("cabecalho", {})
    venda = sprints(r["provavel"]) * SEMANAS_POR_SPRINT
    parte = parte_lacunas(entrada, r)
    parte = f" ({parte}; lacunas na seção @@lacunas@@)" if parte else ""
    projeto = d.get("projeto", entrada.get("projeto", "Projeto"))
    s = [f"# {projeto}", ""]
    s.append(f"**Status:** {STATUS[status]}" + (f" — {'; '.join(motivos)}" if motivos else ""))
    if status == "parado":
        s.append("")
        s.append(f"> **Faixa indicativa, não vender:** otimista {semanas(r['otimista'])} · provável "
                 f"{semanas(r['provavel'])} · conservador {semanas(r['conservador'])} semanas. "
                 "Itens que travam o projeto pesam zero na conta e **não** estão na faixa:")
        s.append("")
        s.append(lista(r["paradas"]))
        s.append("")
        s.append("**Preço:** não calculado (projeto parado).")
    else:
        s.append("")
        s.append(f"**Prazo recomendado:** {venda} semanas ({venda // SEMANAS_POR_SPRINT} sprints de {SEMANAS_POR_SPRINT} semana{'s' if SEMANAS_POR_SPRINT != 1 else ''}){parte}, mais as semanas off.")
        s.append(f"**Faixa:** otimista {semanas(r['otimista'])} · provável {semanas(r['provavel'])} · "
                 f"conservador {semanas(r['conservador'])} semanas. Não vender abaixo de {semanas(r['otimista'])}.")
        s.append(f"**Preço (provisório):** {reais(preco['subtotal'])} (base)" + (f"; com a margem do porte {preco['porte']}{' (assumido, a confirmar)' if preco['porte_assumido'] else ''}, {reais(preco['total_min'])} a {reais(preco['total_max'])}") + " — ver seção @@preco@@.")
    if r.get("a_confirmar"):
        ac = r["a_confirmar"]
        s.append(f"**Fora da conta:** {ac['jornadas']} {'jornada' if ac['jornadas'] == 1 else 'jornadas'} a confirmar. Se entrarem: +{fmt(ac['semanas'][1])} semanas "
                 f"no provável, vender {ac['venda_com']}.")
    if sdim:
        s.append(linha_avanco(sdim))
    s += ["", f"**Cliente/projeto:** {cab.get('cliente_projeto', projeto)} · **Gerente:** {cab.get('responsavel_comercial') or '______'}"
          f" · **Data:** {cab.get('data_envio') or '______'}"]
    calls = [f"{c.get('call', '?')} ({c.get('data', 'sem data')})" for c in cab.get("transcricoes", [])]
    s.append(f"**Insumos:** {', '.join(calls) or 'nenhuma transcrição'}.")

    numeros = {}

    def sec(chave, titulo, corpo):
        """Numeração sequencial só das seções que existem (sem buracos). Referências usam @@chave@@."""
        if corpo:
            numeros[chave] = len(numeros) + 1
            s.extend(["", f"## {numeros[chave]}. {titulo}", "", corpo])

    pb, vg = d.get("problema", {}), d.get("visao_geral", {})
    corpo = []
    if pb.get("dor"):
        corpo.append(pb["dor"])
    if pb.get("problemas"):
        corpo.append(lista(pb["problemas"]))
    for rot, c in (("Tipo de aplicação", "tipo"), ("Público-alvo", "publico"), ("Proposta de valor", "proposta_valor")):
        if vg.get(c):
            corpo.append(f"**{rot}:** {vg[c]}")
    if vg.get("principios"):
        corpo.append(lista(vg["principios"]))
    sec("problema", "Problema e visão geral", "\n\n".join(corpo))
    sec("qualificacao", "O que o cliente disse (ficha de qualificação)", bloco_ficha(d, sdim))

    pf = d.get("perfis", {})
    sec("perfis", "Perfis de acesso", tabela(["Perfil", "O que faz", "Observações de permissão"], pf.get("tabela", []))
        if pf.get("tabela") else "")
    if d.get("dimensionamento", {}).get("inventario"):
        sec("jornadas", "Jornadas confirmadas nas reuniões",
            tabela(["Jornada", "Quem faz", "Onde", "Regra, cálculo ou integração", "Citação"],
                   d["dimensionamento"]["inventario"]))
    if d.get("fluxo"):
        linhas = [[i, e.get("etapa", "") + (f" [decisão futura do cliente: {e['pendente']}]" if e.get("pendente") else ""),
                   e.get("quem", ""), e.get("dados") or "a confirmar", e.get("validacoes") or "a confirmar"]
                  for i, e in enumerate(d["fluxo"], 1)]
        vazias = [str(i) for i, e in enumerate(d["fluxo"], 1) if not e.get("dados")]
        if vazias:
            print("AVISO: fluxo principal sem 'dados' nas etapas " + ", ".join(vazias) +
                  " (ficou 'a confirmar'). Preencher com o que a etapa guarda ou pede.", file=sys.stderr)
        s.extend(["", "### Fluxo principal, etapa por etapa", "",
                  tabela(["#", "O que acontece", "Quem faz", "Dados", "Validações"], linhas)])
    sec("regras", "Regras de negócio", tabela(["Regra", "O que garante"], d.get("regras", [])) if d.get("regras") else "")
    mods = d.get("modulos_criticos", [])
    sec("integracoes", "Integrações e módulos críticos",
        "\n\n".join(f"**{m.get('nome', '')}**\n" + lista(m.get("detalhe", [])) +
                    (f"\n- MVP: {m['mvp']}" if m.get("mvp") else "") +
                    (f"\n- Futuro ou dependente de terceiro: {m['futuro']}" if m.get("futuro") else "")
                    for m in mods))
    seg = d.get("seguranca", [])
    sec("seguranca", "Segurança, dados e rastreabilidade", lista(f"**{k}:** {v}" for k, v in seg) if seg else "")
    sec("roadmap", "Roadmap: MVP e futuro", tabela(["Fase", "Entrega", "Natureza"], d.get("roadmap", [])) if d.get("roadmap") else "")
    st = d.get("stack", {})
    corpo = []
    if st.get("itens"):
        corpo.append(lista(f"**{k}:** {v}" for k, v in st["itens"]))
    corpo.append("_Stack provisória (React, Nest e PostgreSQL, decisão de 08/12/2026), sempre como premissa a validar com o tech lead de CCE na imersão._")
    sec("stack", "Stack proposta", "\n\n".join(corpo))
    cr = d.get("cronograma", {})
    if cr.get("sprints"):
        linhas = [[x[0], x[1] + (f" [depende de: {x[2]}]" if len(x) > 2 and x[2] else "")] for x in cr["sprints"]]
        nota = ""
        if len(cr["sprints"]) * SEMANAS_POR_SPRINT != venda:
            nota = (f"\n\n> ⚠️ O cronograma tem {len(cr['sprints'])} sprints ({len(cr['sprints']) * SEMANAS_POR_SPRINT} semanas), "
                    f"mas a venda é de {venda} semanas. Corrigir antes de usar.")
        sec("cronograma", "Cronograma sprint a sprint", tabela(["Sprint", "Entregas previstas"], linhas) + nota)

    if status == "parado":
        sec("preco", "Precificação", "Não calculada: projeto parado no F0.")
    else:
        linhas = [[n, equipe(cfg, t), cfg["tipo_semana_por_fase"][t], fmt(w), reais(c), reais(v)] for n, t, w, c, v in preco["linhas"]]
        linhas.append(["**Preço-base**", "", "", f"**{venda}**", "", f"**{reais(preco['subtotal'])}**"])
        if preco["margem"]:
            mn, mx = preco["margem"]
            linhas.append([f"Margem do porte {preco['porte']}{' (assumido)' if preco['porte_assumido'] else ''} ({mn:.0%} a {mx:.0%})", "", "", "", "", f"{reais(preco['subtotal'] * mn)} a {reais(preco['subtotal'] * mx)}"])
            linhas.append(["**Preço sugerido** (ponto médio da margem)", "", "", "", "", f"**{reais(preco['total'])}**"])
        deploy = ("O deploy fica com o cliente: está fora do escopo, do prazo e do preço, e a garantia de 90 dias não se aplica."
                  if r["deploy_pelo_cliente"] else "")
        nota_margem = (f"Margem para o porte **{preco['porte']}** do cliente: de {reais(preco['total_min'])} a {reais(preco['total_max'])}. "
                       "Quem escolhe o ponto dentro da faixa é o gerente com o revisor de CCE.")
        if preco["porte_assumido"]:
            nota_margem = ("**Porte do cliente não informado: usei o médio (10 a 15%) por padrão.** Confirmar o porte com o gerente "
                           "(pequeno 5 a 10%, médio 10 a 15%, grande até 20% [a validar]). " + nota_margem)
        sec("preco", "Precificação (provisória)",
            tabela(["Fase", "Equipe (referência)", "Tipo de semana", "Semanas", "Valor por semana", "Preço"], linhas) +
            f"\n\nPreço-base = semanas centrais de cada fase × valor da semana (cheia R$ {cfg['valor_semana']['cheia']:,.0f}; tranquila R$ {cfg['valor_semana']['tranquila']:,.0f}). ".replace(",", ".") +
            "A equipe é só referência (cargo e quantidade) e não entra na conta. " + nota_margem +
            " Sem design na conta. Semanas off e garantia de 90 dias não são cobradas. " + deploy +
            conferencia_preco(preco["subtotal"], venda, cfg))
    pr = d.get("prototipo_briefing", {})
    if pr:
        corpo = []
        if pr.get("fidelidade"):
            corpo.append(f"**Fidelidade:** {pr['fidelidade']}")
        br = pr.get("branding")
        if isinstance(br, dict) and br.get("cor_primaria"):
            corpo.append(f"**Branding do cliente:** cor principal {br['cor_primaria']}" + (f", secundária {br['cor_secundaria']}" if br.get("cor_secundaria") else "")
                         + (f", fonte {br['fonte']}" if br.get("fonte") else "") + ".")
        elif br:
            corpo.append(f"**Branding do cliente:** {br}")
        telas = pr.get("telas") or []
        if telas and isinstance(telas[0], dict):
            corpo.append("**Telas do protótipo:** " + "; ".join(
                f"{t['titulo']} ({', '.join(t.get('perfis', []))}; {'celular' if t.get('plataforma') == 'app' else 'painel web'})" for t in telas if t.get("titulo") and t.get("menu", True)) + ".")
        elif telas:
            corpo.append("**Telas prioritárias:** " + ", ".join(map(str, telas)))
        sec("prototipo", "Briefing para o protótipo", "\n\n".join(corpo))
    sec("cases", "Cases (padrão, o gerente tira ou coloca)", lista(d.get("cases", [])) if d.get("cases") else "")
    abertos = d.get("pontos_abertos", [])
    textos = [a["texto"] if isinstance(a, dict) else a for a in abertos]
    sec("abertos", "Pontos em aberto", lista(textos) if textos else "**Alerta:** nenhum ponto em aberto listado.")
    dim = d.get("dimensionamento", {})
    # Todo ponto em aberto que muda escopo, prazo ou preço vira pergunta ao cliente (sem duplicar).
    linhas_lac = [list(x) for x in dim.get("lacunas", [])]
    for a in abertos:
        if isinstance(a, dict) and a.get("muda_escopo"):
            pergunta = a.get("pergunta")
            if not pergunta:
                print(f"AVISO: ponto em aberto que muda escopo sem 'pergunta': {a['texto'][:60]}", file=sys.stderr)
                continue
            if not any(pergunta == x[2] for x in linhas_lac if len(x) > 2):
                linhas_lac.append(["Ponto em aberto", a["texto"], pergunta, a.get("provisorio", "a confirmar")])
    if sdim:
        sec("avanco", "Scorecard de qualificação e decisão de avanço", bloco_avanco(sdim))
        sec("checklist", "Checklist técnico", bloco_checklist(sdim))
    sec("lacunas", "Perguntas para o cliente (via gerente)",
        tabela(["Assunto", "O que não ficou claro nas reuniões", "Pergunta para o cliente", "O que assumimos por enquanto"], linhas_lac)
        if linhas_lac else "Sem perguntas: tudo veio das reuniões.")
    msg = [f"Dimensionamento de **{projeto}** — status {STATUS[status]}."]
    if r["paradas"]:
        msg.append("Pontos que travam e preciso que você avalie:\n" + lista(r["paradas"]))
    if dim.get("atencao"):
        msg.append("Pontos de atenção:\n" + lista(dim["atencao"]))
    if r["alertas"]:
        msg.append("Alertas da régua:\n" + lista(r["alertas"]))
    if d.get("duvidas_revisor"):
        msg.append("Dúvidas:\n" + lista(d["duvidas_revisor"]))
    msg.append("Os pesos desta régua são de partida e ainda não foram calibrados para a CCE.")
    sec("revisor", "Mensagem para o revisor de CCE", "\n\n".join(msg))

    s.extend(["", "## Anexo — Memória do dimensionamento", "",
              "_Régua em semanas, com pesos mínimo / central / máximo por fase. "
              "Sem buffer percentual na faixa. Pesos a validar pelo revisor de CCE._", "",
              tabela(["Fase", "Mín", "Central", "Máx", "Critério"],
                     [[n, fmt(a), fmt(b), fmt(c), dim.get("criterios", {}).get(n.split()[0], "")]
                      for n, (a, b, c) in r["fases"].items()] +
                     [["**Total**", fmt(r["otimista"]), fmt(r["provavel"]), fmt(r["conservador"]),
                       f"Fator de formato: {r['fator_formato_detalhe']}"]])])
    for rot, chave in (("Suposições", "suposicoes"), ("Ajustes de fronteira", "fronteira"),
                       ("Pontos para a imersão", "imersao"), ("Observações", "observacoes")):
        if dim.get(chave):
            s.extend(["", f"### {rot}", "", lista(dim[chave])])
    if dim.get("cortes"):
        s.extend(["", "### O que cortar", "", tabela(["Corte", "Economia estimada"], dim["cortes"])])
    if dim.get("precedente"):
        s.extend(["", "### Caso de referência (em semanas)", "", dim["precedente"]])
    versao = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "VERSION"), encoding="utf8").read().strip()
    s.extend(["", f"_Skill de dimensionamento CCE v{versao}._", "", f"<!-- contrato-md: v{CONTRATO} · skill {versao} -->", ""])
    texto = "\n".join(s)
    return re.sub(r"@@(\w+)@@", lambda m: str(numeros.get(m.group(1), "?")), texto)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada")
    ap.add_argument("--saida", default=None)
    ap.add_argument("--config", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "precificacao.json"))
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    d = ler_entrada(a.entrada)
    entrada = d.get("dimensionamento", {}).get("entrada")
    if not entrada:
        sys.exit("Erro: falta dimensionamento.entrada (o JSON da régua).")
    cfg = json.load(open(a.config, encoding="utf8"))
    try:
        r = calcular(entrada)
    except EntradaInvalida as erro:
        sys.exit(f"Erro em dimensionamento.entrada: {erro}")
    if r["rejeicoes"]:
        pasta = a.saida or os.path.dirname(os.path.abspath(a.entrada))
        os.makedirs(pasta, exist_ok=True)
        destino = os.path.join(pasta, nome_arquivo_rejeicao(d.get("projeto", entrada.get("projeto", "Projeto"))))
        open(destino, "w", encoding="utf8").write(montar_rejeicao(d, entrada, r))
        print(f"MD: {destino}")
        print("Status: rejeitado no F0 (sem faixa e sem preço)")
        print("REJEITADO:", *r["rejeicoes"], sep="\n  - ")
        print(proximos_passos.texto(proximos_passos.rejeitado(any("sla" in x.lower() or "sustenta" in x.lower() for x in r["rejeicoes"]))))
        return
    status, motivos = calcular_status(d, entrada, r)
    venda = sprints(r["provavel"]) * SEMANAS_POR_SPRINT
    preco = precificar(r, venda, cfg, (d.get("cabecalho") or {}).get("porte_cliente")) if status != "parado" else None
    seg = avanco.calcular(d, entrada, r, status, venda, LACUNAS_TRANSCRICAO)
    texto = montar(d, r, entrada, status, motivos, preco, cfg, seg)
    pasta = a.saida or os.path.dirname(os.path.abspath(a.entrada))
    os.makedirs(pasta, exist_ok=True)
    destino = os.path.join(pasta, nome_arquivo(d.get("projeto", entrada.get("projeto", "Projeto"))))
    open(destino, "w", encoding="utf8").write(texto)
    print(f"MD: {destino}")
    print(f"Status: {status}" + (f" ({'; '.join(motivos)})" if motivos else ""))
    print(f"Faixa: otimista {semanas(r['otimista'])} · provável {semanas(r['provavel'])} · conservador {semanas(r['conservador'])} · vender {venda}")
    if preco:
        print(f"Preço-base: {reais(preco['subtotal'])} · porte {preco['porte']}{' (ASSUMIDO: não informado; perguntar ao usuário)' if preco['porte_assumido'] else ''}: {reais(preco['total_min'])} a {reais(preco['total_max'])} (sugerido {reais(preco['total'])})")
    else:
        print("Preço: não calculado (parado)")
    print(f"Scorecard: {seg['verdes']} verdes, {seg['amarelos']} amarelos, {len(seg['vermelhos'])} vermelhos; decisão de avanço: {seg['decisao']}; "
          f"rota sugerida (provisória): {seg['rota']['codigo']}; checklist técnico: {sum(1 for l in seg['checklist'] if l['status'] == 'aberto')} tema(s) em aberto")
    if r["paradas"]:
        print("PARADO:", *r["paradas"], sep="\n  - ")
    print(proximos_passos.texto(proximos_passos.passos(d, status, bool(glob.glob(os.path.join(pasta, "[[]Protótipo[]]*.html"))), bool(d.get("dimensionamento", {}).get("cortes")), seg)))


if __name__ == "__main__":
    main()
