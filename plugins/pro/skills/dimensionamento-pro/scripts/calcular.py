#!/usr/bin/env python3
"""Dimensiona um projeto de processos de PRO (Exploração, Construção, Resolução) pela régua v1.2. NÃO calcula preço.
Escreve:
  Dimensionamento PRO - <cliente>.md   — fluxos com pontuação, trilha e marcha, risco de 4ª marcha, três cenários de prazo por fase,
                                         SIPOC e fluxo macro, artefatos de uso sugeridos, premissas de ROI, perguntas e pedido de revisão
  Estrutura da proposta - <cliente>.md — entrada da proposta-pro (Investimento fica PENDENTE até a skill precificacao-pro)
  Briefing para a CCE - <cliente>.md   — só na rota Sistema
  resultado.json                       — entrada da skill precificacao-pro e da calculadora de ROI
Uso: python3 calcular.py entrada.json --saida <pasta>      (sem --saida: só imprime o resumo)
O script não inventa conteúdo: o que falta sai PENDENTE e vira pergunta. Regras: references/regua.md."""
import json, math, os, re, sys

# ---------------- régua v1.2 ----------------
IMERSAO = {"administrativa_simples": (1, 1), "padrao_multiarea": (2, 2), "industrial": (3, 3), "muitos_sistemas": (3, 4)}
IMERSAO_NOME = {"administrativa_simples": "Área administrativa simples", "padrao_multiarea": "Administrativa padrão ou multiárea",
                "industrial": "Chão de fábrica ou industrial", "muitos_sistemas": "Muitos sistemas ou automação"}
MAPEAMENTO = {"levantamento": (0.5, 1), "baixa": (0.75, 1), "media": (1.25, 2), "alta": (2, 3)}   # (semanas de trabalho, reuniões) por fluxo — régua 3.2
TIPO_NOME = {"levantamento": "Só levantamento", "baixa": "Baixa", "media": "Média", "alta": "Alta"}
RITMO_MAPEAMENTO, RITMO_DECISAO, RITMO_PONTO_FOCAL = 2, 1, 1.5   # reuniões por semana — régua 4.1
CENARIOS = {"otimista": (1.5, 0.0), "provavel": (1.0, 0.15), "conservador": (0.75, 0.25)}   # (multiplicador do ritmo, folga) — régua 4.2
SISTEMA_REF = (5, 9)   # rota Sistema: 25 dias úteis de referência, até 45 nos complexos (semanas) — régua 6.4
ARTEFATO = {1: (1, 1, 0), 2: (2, 3, 1), 3: (3, 4, 1)}   # construção mín, máx, uso assistido — régua 4.4
MARCHA_NOME = {1: "1ª Arranque (POP, RACI, checklist)", 2: "2ª Tração (planilha, Power Query, formulário)", 3: "3ª Aceleração (skill ou agente no ambiente do cliente)", 4: "4ª Cruzeiro (sistema ou integração, com a CCE)"}
TRILHAS = ["Previsível", "Enxuto", "Visível", "Fluido", "Automático", "Sistema"]
PEDEM_DADO = {"Previsível", "Enxuto", "Visível"}
ARTEFATO_TRILHA = {  # playbook, slide 6
    "Previsível": "FMEA vivo, checklist digital", "Enxuto": "Simulador de capacidade e escala", "Visível": "Dashboard com cartas de controle (2ª marcha, régua 4.4)",
    "Fluido": "Calculadora de reposição, scorecard", "Automático": "Skills e agente de POPs", "Sistema": "Especificação para a CCE"}
FERRAMENTAS_TRILHA = {  # régua 5: o que soma à Construção
    "Previsível": "PFMEA: 1 a 2 sem por fluxo crítico; Plano de Controle: 1 sem; 8D: 2 a 4 sem por problema, em paralelo",
    "Enxuto": "Balanceamento e ECRS: 1 a 2 sem; SMED: ~2 sem por setup piloto",
    "Visível": "MSA: 1 sem; dashboard com cartas de controle (2ª marcha)",
    "Fluido": "ABC/XYZ: 1 sem; política de estoque: 1 a 2 sem; scorecard de fornecedor (IQF): 1 sem",
    "Automático": "pela marcha do Câmbio", "Sistema": "rota Sistema"}
PS = [("quem_sofre", "Quem sofre com o problema"), ("o_que_acontece_e_onde", "O que acontece e onde"),
      ("quanto_custa_hoje", "Quanto custa hoje"), ("como_saber_que_resolveu", "Como vamos saber que resolveu")]
PASSOS = ["Entender por que mudar", "Querer mudar", "Saber como", "Conseguir fazer", "Manter"]
SEM_MES = 4.33
FATOR_DADO = {"disponivel": 0, "parcial": 1, "inexistente": 2}

ERROS, AVISOS, PERG_AUTO = [], [], []

def teto(x): return int(math.ceil(x - 1e-9))
def fmt(x): return str(int(x)) if float(x).is_integer() else str(x).replace(".", ",")
def txt(v, padrao="PENDENTE"): return v if (v not in (None, "", [])) else padrao
def val(d, k):
    v = d.get(k)
    return v.get("valor") if isinstance(v, dict) else v
def exige(e, chave):
    if e.get(chave) in (None, "", []): ERROS.append(f"falta '{chave}'")

def tipo_fluxo(f):
    """Tipo de mapeamento do fluxo (régua 3.1 e 3.2). 'levantamento' é à parte; senão pontua os quatro fatores ou usa a complexidade informada."""
    if f.get("tipo") == "levantamento" or f.get("complexidade") == "levantamento":
        f["_tipo"], f["_pontos"] = "levantamento", None; return
    fat = f.get("fatores")
    if fat:
        a, s, p, d = fat.get("atividades"), fat.get("sistemas"), fat.get("passagens"), fat.get("dado")
        if None in (a, s, p) or d not in FATOR_DADO:
            ERROS.append(f"fluxo '{f.get('nome','?')}': fatores precisam de atividades, sistemas, passagens (números) e dado (disponivel, parcial ou inexistente)"); return
        pts = (0 if a <= 7 else 1 if a <= 15 else 2) + (0 if s <= 1 else 1 if s == 2 else 2) + (0 if p <= 1 else 1 if p <= 3 else 2) + FATOR_DADO[d]
        f["_pontos"] = pts; f["_tipo"] = "baixa" if pts <= 2 else "media" if pts <= 5 else "alta"
        if f.get("complexidade") in MAPEAMENTO and f["complexidade"] != f["_tipo"]:
            AVISOS.append(f"Fluxo '{f['nome']}': a pontuação ({pts}) dá {TIPO_NOME[f['_tipo']]}; a complexidade informada ({f['complexidade']}) foi ignorada.")
    elif f.get("complexidade") in MAPEAMENTO:
        f["_tipo"], f["_pontos"] = f["complexidade"], None
        AVISOS.append(f"Fluxo '{f['nome']}': sem os quatro fatores (atividades, sistemas, passagens, dado); tipo {TIPO_NOME[f['complexidade']]} informado direto, sem pontuação.")
    else:
        ERROS.append(f"fluxo '{f.get('nome','?')}': informe `fatores` ou `complexidade` (levantamento, baixa, media ou alta)")

# ---------------- conta de prazo ----------------
def calcular(e):
    for k in ("projeto", "cliente", "problem_statement", "trilha", "imersao", "fluxos", "marcha"):
        exige(e, k)
    if ERROS: return None
    trilha = val(e, "trilha")
    if trilha not in TRILHAS: ERROS.append(f"trilha '{trilha}' desconhecida; use {', '.join(TRILHAS)}")
    imersao = val(e, "imersao")
    if imersao not in IMERSAO: ERROS.append(f"imersao '{imersao}' desconhecida; use {', '.join(IMERSAO)}")
    fluxos = e["fluxos"]; opcionais = e.get("fluxos_opcionais", [])
    for f in fluxos + opcionais: tipo_fluxo(f)
    m = e["marcha"]; marcha = val(e, "marcha")
    padronizado = m.get("processo_padronizado") if isinstance(m, dict) else e.get("processo_padronizado")
    if marcha not in (1, 2, 3, 4): ERROS.append("marcha deve ser 1, 2, 3 ou 4")
    lentes = [l["nome"] if isinstance(l, dict) else l for l in e.get("lentes_adicionais", [])]
    dado = val(e, "dado_medido")
    if dado is None and (trilha in PEDEM_DADO or set(lentes) & PEDEM_DADO):
        ERROS.append("falta 'dado_medido' (a trilha ou a lente depende de dado medido)")
    if ERROS: return None
    if marcha == 4 and padronizado is False:
        AVISOS.append("Ninguém arranca em quarta (playbook): o processo não está padronizado. Gerente e coordenador de negócios decidem a rota (Sistema ou Exploração primeiro).")
    rota = "Sistema" if marcha == 4 or trilha == "Sistema" else "Padrão"

    ps = e["problem_statement"]; status_ps = {}
    for k, rot in PS:
        it = ps.get(k) or {}
        st = (it.get("status") or "aberto").lower() if it.get("texto") else "aberto"
        status_ps[k] = dict(rot=rot, texto=it.get("texto", ""), status=st, origem=it.get("origem", ""))
        if st == "aberto":
            PERG_AUTO.append(dict(assunto="Problem Statement", nao_claro=f"{rot}: não respondido na reunião", pergunta=it.get("pergunta") or f"{rot}?", assumimos="nada; fica PENDENTE"))

    # ritmo e frentes (régua 4.1)
    ritmo = e.get("ritmo") or {}
    r_map = float(ritmo.get("mapeamento", RITMO_MAPEAMENTO))
    r_dec = float(ritmo.get("decisao", RITMO_PONTO_FOCAL if ritmo.get("ponto_focal_dedicado") else RITMO_DECISAO))
    frentes = val(e, "frentes")
    if frentes is None:
        frentes = 1
        AVISOS.append("Frentes paralelas de mapeamento assumidas: 1. A régua pede 1 quando um único comitê valida tudo, mesmo com 2 consultores. Se os consultores mapeiam fluxos diferentes ao mesmo tempo, informar `frentes`.")
    frentes = max(1, int(frentes))

    # equipe (régua 6.1): 2 ativos como padrão; 3 com artefato na 2ª ou 3ª marcha ou mais de duas frentes
    cons = val(e, "consultores")
    cons_inferido = cons is None
    if cons_inferido:
        cons = 3 if (marcha in (2, 3) or frentes > 2) else 2
        AVISOS.append(f"Consultores ativos: {cons} (régua 6.1: 2 como padrão; 3 com artefato na 2ª ou 3ª marcha ou mais de duas frentes de mapeamento; o terceiro entra no projeto todo). Confirmar. Gerente e CS não entram.")

    n = len(fluxos)
    trab = sum(MAPEAMENTO[f["_tipo"]][0] for f in fluxos)
    reun = sum(MAPEAMENTO[f["_tipo"]][1] for f in fluxos)
    precisa_campo = (trilha in PEDEM_DADO or bool(set(lentes) & PEDEM_DADO)) and not dado
    campo_ana = (1, 2) if precisa_campo else (0, 0)          # régua 4.3: +1 a 2 sem se a coleta não coube na imersão
    campo_map = float(e.get("campo_mapeamento_semanas", 0))  # régua 4.1: visitas, coleta, cronoanálise (corre sem depender de reunião)
    ana = 1.75 + 0.5 * len(lentes)                           # régua 4.3
    ferr = float(e.get("ferramentas_trilha_semanas", 0))
    if not ferr and trilha not in ("Automático", "Sistema"):
        AVISOS.append(f"Ferramentas da trilha {trilha} que não correm em paralelo: {FERRAMENTAS_TRILHA[trilha]}. Informar `ferramentas_trilha_semanas` se somarem à Construção; sem isso, soma 0.")
    tobe = 0.6 * trab                                        # régua 4.4
    pop = 0.5 * n * (0.5 if e.get("pop_com_skill") else 1)
    art = (0, 0, 0) if marcha == 4 else ARTEFATO[marcha]
    exp, con, exp_raw, con_raw = [], [], [], []
    for nome, (mult, folga) in CENARIOS.items():
        baixa = nome == "otimista"
        im = IMERSAO[imersao][0 if baixa else 1]
        asis = max(trab / frentes, reun / (r_map * mult)) + campo_map
        cana = campo_ana[0 if baixa else 1]
        er = im + asis - 1 + ana + cana
        artsem = (art[0] if baixa else art[1]) + art[2]
        cr = 0.5 + max(tobe + pop, artsem) + ferr
        if rota == "Sistema":
            cr = max(cr, SISTEMA_REF[0] if nome != "conservador" else SISTEMA_REF[1])
        exp_raw.append(er); con_raw.append(cr)
        exp.append(teto(er * (1 + folga))); con.append(teto(cr * (1 + folga)))
    if rota == "Sistema":
        AVISOS.append(f"Rota Sistema: a Construção de PRO é a especificação (referência de 25 dias úteis, até 45 nos casos complexos: {SISTEMA_REF[0]} a {SISTEMA_REF[1]} semanas). A construção do sistema é dimensionada pela CCE (skill dimensionamento-cce) e entra pela Conta Fluxo.")
    cce = e.get("cce_dimensionamento") or {}
    if rota == "Sistema" and not cce.get("semanas"):
        AVISOS.append("Rota Sistema sem o dimensionamento da CCE: rodar a skill dimensionamento-cce com o `Briefing para a CCE` e preencher `cce_dimensionamento`.")
    for nome, r_, lim in (("Exploração", exp, (4, 10)), ("Construção", con, (4, 9 if rota == "Sistema" else 8))):
        if exp_raw and (r_[1] < lim[0] or r_[1] > lim[1]):
            AVISOS.append(f"{nome} provável fora da faixa típica da régua ({lim[0]} a {lim[1]} semanas): {r_[1]}. Conferir os fluxos e a marcha.")

    res = e.get("resolucao") or {}
    res_m = int(res.get("meses", 3))
    if not 3 <= res_m <= 6: ERROS.append("resolucao.meses deve ficar entre 3 e 6"); return None

    adic = []
    for f in opcionais:
        w = MAPEAMENTO[f["_tipo"]][0]
        adic.append(dict(nome=f["nome"], semanas=teto((w + 0.6 * w + 0.5) * 1.15), motivo=f.get("motivo", "")))
    opcoes = [dict(opcao="Exploração", inclui="Exploração completa", prazo=f"{exp[1]} semanas", rec=False),
              dict(opcao="Construção", inclui="Exploração + Construção", prazo=f"{exp[1] + con[1]} semanas", rec=True),
              dict(opcao="Resolução", inclui="As três fases", prazo=f"{exp[1] + con[1]} semanas + {res_m} meses", rec=False)]
    return dict(trilha=trilha, lentes=lentes, imersao=imersao, fluxos=fluxos, reun=reun, trab=trab, marcha=marcha, padronizado=padronizado, rota=rota, cce=cce,
                frentes=frentes, r_map=r_map, r_dec=r_dec, cons=cons, cons_inferido=cons_inferido, exp=exp, con=con, exp_p=exp[1], con_p=con[1], exp_raw=exp_raw, con_raw=con_raw,
                campo_map=campo_map, campo_ana=campo_ana, ana=ana, tobe=tobe, pop=pop, art=art, ferr=ferr, res_m=res_m, opcoes=opcoes, adic=adic, status_ps=status_ps, dado=dado)

def status_geral(r, e):
    if r["status_ps"]["quanto_custa_hoje"]["status"] == "aberto":
        return "🚩 Parado", "Quanto custa hoje está em aberto: a proposta não sai sem o custo da dor (conta aberta) ou o risco."
    if r["rota"] == "Sistema" and not r["cce"].get("semanas"):
        return "⚠️ Atenção", "Rota Sistema: falta o dimensionamento da CCE (skill dimensionamento-cce)."
    if any(v["status"] == "aberto" for v in r["status_ps"].values()) or r["cons_inferido"] or e.get("perguntas") or PERG_AUTO:
        return "⚠️ Atenção", "Há perguntas ou premissas sem fonte; revisar antes de validar."
    return "✅ Pronto para revisão", "Aguardando a revisão do coordenador de negócios."
# ---------------- documento 1: dimensionamento (sem preço) ----------------
def doc_dimensionamento(e, r):
    L = []; A = L.append
    st, st_txt = status_geral(r, e)
    A(f"# [Dimensionamento PRO] {e['projeto']}\n")
    reun = "; ".join(f"{x.get('call','reunião')} ({x.get('data','')})" for x in e.get("reunioes", [])) or "não informado"
    A(f"**Cliente:** {e['cliente']}  \n**Reuniões usadas:** {reun}  \n**Status:** {st}. {st_txt}")
    A("  \n**Revisão:** solicitada ao **coordenador de negócios**, responsável por revisar e aprovar este dimensionamento antes do preço.")
    A("  \n**Preço final:** em aberto. Só é calculado (skill `precificacao-pro`) depois que este dimensionamento for validado, com as perguntas respondidas e a versão aprovada.\n")
    if not e.get("transcricao_disponivel", True):
        A("> **Sem transcrição:** a transcrição da reunião é necessária para o bom funcionamento das skills; toda reunião deve ser transcrita. O dimensionamento segue, mas com mais premissas sem fonte.\n")
    A("> Régua de dimensionamento v1.2. Prazos em semanas contratuais (arredondadas para o inteiro seguinte).\n")
    A("## 1. Resumo\n")
    A(f"- **Dor:** {txt(r['status_ps']['quanto_custa_hoje']['texto'])}")
    A(f"- **Trilha:** {r['trilha']}" + (f", com a lente {', '.join(r['lentes'])}" if r["lentes"] else "") + f" · **marcha:** {MARCHA_NOME[r['marcha']]} · **rota:** {r['rota']}")
    A(f"- **Prazo provável:** Exploração {r['exp_p']} sem. · Construção {r['con_p']} sem. · Resolução {r['res_m']} meses · **consultores ativos:** {r['cons']}" + (" (inferido)" if r["cons_inferido"] else ""))
    A(f"- **Resultado esperado:** {txt(r['status_ps']['como_saber_que_resolveu']['texto'])}\n")
    c = e.get("contexto", {})
    if c:
        A("## 2. Contexto do cliente\n")
        if c.get("resumo"): A(c["resumo"] + "\n")
        if c.get("pessoas"):
            A("| Pessoa | Papel no projeto |\n|---|---|")
            for p in c["pessoas"]: A(f"| {p.get('nome','')} | {p.get('papel','')} |")
            A("")
    if e.get("linguajar"):
        A("**Linguajar do cliente** (jargões e termos a usar em todo material para ele): " + "; ".join(e["linguajar"]) + "\n")
    A("## 3. Problem Statement (a validar no aprofundamento)\n")
    stmt = e["problem_statement"].get("statement")
    if stmt: A(f"> {stmt}\n")
    A("| Pergunta | Resposta | Status | Origem |\n|---|---|---|---|")
    for v in r["status_ps"].values():
        A(f"| {v['rot']} | {v['texto'] or 'a responder'} | [{v['status']}] | {v['origem'] or '—'} |")
    if e.get("falas"):
        A("\n**Falas do cliente (literais):**\n")
        for f in e["falas"]: A(f"- \"{f['texto']}\" — {f.get('quem','')}" + (f" ({f['momento']})" if f.get("momento") else ""))
    A("")
    if e.get("causas"):
        A("## 4. Causas citadas\n")
        A("| Causa | Evidência | Origem |\n|---|---|---|")
        for x in e["causas"]: A(f"| {x.get('causa','')} | {x.get('evidencia','')} | {x.get('origem','')} |")
        A("")
    A("## 5. Trilha, marcha e rota\n")
    A("| Critério | Escolha | Por quê | Status |\n|---|---|---|---|")
    def linha(nome, escolha, chave):
        d = e.get(chave) if isinstance(e.get(chave), dict) else {}
        A(f"| {nome} | {escolha} | {d.get('justificativa', '—')}" + (f" (\"{d['citacao']}\")" if d.get("citacao") else "") + f" | [{d.get('status', 'inferido')}] |")
    linha("Trilha principal", r["trilha"], "trilha")
    for l in e.get("lentes_adicionais", []):
        if isinstance(l, dict): A(f"| Lente adicional (+0,5 sem na análise crítica) | {l['nome']} | {l.get('justificativa','—')} | [{l.get('status','inferido')}] |")
    linha("Imersão", IMERSAO_NOME[r["imersao"]] + f" ({'-'.join(str(x) for x in sorted(set(IMERSAO[r['imersao']])))} sem.)", "imersao")
    linha("Marcha do Câmbio", MARCHA_NOME[r["marcha"]], "marcha")
    linha("Dado medido / linha de base", "sim" if r["dado"] else "não: +1 a 2 semanas de campo na análise crítica", "dado_medido")
    linha("Consultores ativos", str(r["cons"]), "consultores")
    linha("Resolução", f"{r['res_m']} meses", "resolucao")
    rx = e.get("risco_4a_marcha") or {}
    if rx.get("sim") is None:
        risco = "PENDENTE: o diagnóstico cita integração entre sistemas, migração de dados ou desenvolvimento? Se sim, conversar com a CCE antes da proposta."
        PERG_AUTO.append(dict(assunto="Risco de 4ª marcha", nao_claro="Não foi avaliado se há integração, migração de dados ou desenvolvimento", pergunta="O processo exige integrar sistemas, migrar dados ou desenvolver algo novo?", assumimos="sem risco até confirmar"))
    else:
        risco = ("**Sim.** " if rx["sim"] else "Não. ") + txt(rx.get("motivo"), "")
        if rx["sim"]: AVISOS.append("Risco de 4ª marcha: conversar com a coordenação da CCE antes da proposta. A divisão interna da Conta Fluxo não aparece para o cliente.")
    A(f"| Risco de 4ª marcha | {risco} | régua 6.3 | [{rx.get('status', 'inferido')}] |")
    A(f"| Rota | {r['rota']} | {'a CCE dimensiona o sistema' if r['rota'] == 'Sistema' else 'PRO lidera; a CCE entra pela Conta Fluxo só se a Construção chegar à 4ª marcha'}. A rota é decidida pelo gerente e pelo coordenador de negócios; a skill entrega insumos e sugestão | [sugestão] |\n")
    A("## 6. Fluxos, complexidade e SIPOC\n")
    A("Fluxo: processo de ponta a ponta, com início, fim e dono claros.\n")
    A("| Fluxo | Início | Fim | Dono | Atividades | Áreas | Sistemas | Dado faltante | Pontos | Tipo | Semanas | Reuniões |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
    for f in r["fluxos"] + e.get("fluxos_opcionais", []):
        fa = f.get("fatores") or {}
        w, rn = MAPEAMENTO[f["_tipo"]]
        opc = " (opcional)" if f in e.get("fluxos_opcionais", []) else ""
        A(f"| {f['nome']}{opc} | {txt(f.get('inicio'))} | {txt(f.get('fim'))} | {txt(f.get('dono'))} | {txt(fa.get('atividades'))} | {txt(f.get('areas'))} | {txt(f.get('sistemas'))} | {txt(f.get('dado_faltante'))} | {txt(f.get('_pontos'), '—')} | {TIPO_NOME[f['_tipo']]} | {fmt(w)} | {rn} |")
    A("\nPontuação (régua 3.1): atividades até 7 = 0, 8 a 15 = 1, 16 ou mais = 2; sistemas 0–1 = 0, 2 = 1, 3 ou mais = 2; passagens até 1 = 0, 2 a 3 = 1, 4 ou mais = 2; dado disponível = 0, parcial = 1, inexistente = 2. Soma 0–2 baixa, 3–5 média, 6–8 alta. 'Só levantamento' é um tipo à parte.\n")
    A("### SIPOC básico e fluxo macro (5 a 8 caixas) por fluxo, para validar o recorte com o cliente\n")
    for f in r["fluxos"]:
        sp = f.get("sipoc") or {}
        A(f"**{f['nome']}**\n")
        A("| Fornecedores | Entradas | Processo (caixas) | Saídas | Clientes |\n|---|---|---|---|---|")
        A(f"| {txt(sp.get('fornecedores'))} | {txt(sp.get('entradas'))} | {' → '.join(sp['caixas']) if sp.get('caixas') else 'PENDENTE'} | {txt(sp.get('saidas'))} | {txt(sp.get('clientes'))} |\n")
    if e.get("fluxos_opcionais"):
        A("**Opcionais** (citados e fora da prioridade; entram como acréscimo de prazo):\n")
        A("| Opcional | Acréscimo de prazo | Motivo |\n|---|---|---|")
        for a in r["adic"]: A(f"| {a['nome']} | {a['semanas']} semanas | {a['motivo']} |")
        A("")
    A("## 7. Prazo por fase (semanas contratuais)\n")
    A("| Fase | Otimista | Provável (proposta) | Conservador (teto interno) | Reuniões | Consultores ativos |\n|---|---|---|---|---|---|")
    A(f"| Exploração | {r['exp'][0]} | {r['exp'][1]} | {r['exp'][2]} | {r['reun']} de mapeamento a {fmt(r['r_map'])} por semana; decisões a {fmt(r['r_dec'])} por semana | {r['cons']} |")
    A(f"| Construção | {r['con'][0]} | {r['con'][1]} | {r['con'][2]} | 1 de validação por fluxo | {r['cons']} |")
    A(f"| Resolução | {r['res_m']} meses | {r['res_m']} meses | {r['res_m']} meses | 2 por semana no mês 1, depois quinzenal | acompanhamento |\n")
    A("Cenários (régua 4.2): otimista = 1,5 vez o ritmo e 0% de folga; provável = ritmo padrão e 15%; conservador = 0,75 vez o ritmo e 25%.\n")
    if r["rota"] == "Sistema":
        c = r["cce"]; sem = c.get("semanas") or {}
        A("### Rota Sistema: construção do sistema (CCE)\n")
        A("- A Construção de PRO é a especificação. O prazo e o preço do sistema vêm da skill `dimensionamento-cce` (arquivo `Briefing para a CCE`).")
        if sem: A(f"- **Dimensionamento da CCE:** {txt(sem.get('otimista'))} / {txt(sem.get('provavel'))} / {txt(sem.get('conservador'))} semanas (otimista / provável / conservador); preço provisório {txt(c.get('preco_provisorio'))}. Origem: {txt(c.get('origem'), 'skill dimensionamento-cce')}.")
        else: A("- **Dimensionamento da CCE: PENDENTE.**")
        A("")
    art = e.get("artefato_de_uso", {})
    A("## 8. Artefato de uso e ferramentas\n")
    A(f"- **Artefato de uso sugerido (trilha {r['trilha']}, {MARCHA_NOME[r['marcha']].split(' (')[0]}):** {ARTEFATO_TRILHA[r['trilha']]}. Marcha pelo Câmbio Fluxo, conforme a régua 4.4.")
    if art.get("nome"): A(f"- **Proposto para este cliente:** {art['nome']}. {art.get('descricao','')}")
    else: A("- **Proposto para este cliente:** PENDENTE (definir com o cliente no aprofundamento).")
    A(f"- **Ferramentas da trilha que somam à Construção:** {FERRAMENTAS_TRILHA[r['trilha']]}.")
    for f in e.get("ferramentas", [])[:3]: A(f"- **{f['ferramenta']}:** {f['o_que_faz']}")
    A("")
    A("## 9. Entregáveis e critérios de aceite\n")
    A("| Fase | Entregável | Critério de aceite |\n|---|---|---|")
    for x in e.get("entregaveis", []):
        crit = x.get("criterio_de_aceite", "")
        if not re.search(r"\d", crit): AVISOS.append(f"Entregável '{x.get('entregavel')}': critério sem meta calculável ('{crit[:40]}')")
        A(f"| {x.get('fase','')} | {x.get('entregavel','')}{' (artefato de uso)' if x.get('artefato_de_uso') else ''} | {txt(crit)} |")
    A("")
    A("## 10. Indicadores e Retorno de 60 dias\n")
    A("| Indicador | Linha de base (medida na imersão) | Meta | Como medir | Quem mede |\n|---|---|---|---|---|")
    for x in e.get("indicadores", []):
        A(f"| {x.get('indicador','')} | {txt(x.get('valor_de_partida'))} | {txt(x.get('meta'))} | {txt(x.get('como_medir'))} | {txt(x.get('quem_mede'))} |")
    A("")
    A("## 11. Gestão da mudança\n")
    A("| Passo | Quando | O que fazemos |\n|---|---|---|")
    gm = {x.get("passo"): x for x in e.get("gestao_da_mudanca", [])}
    for p_ in PASSOS:
        x = gm.get(p_, {}); A(f"| {p_} | {txt(x.get('quando'))} | {txt(x.get('o_que_fazemos'))} |")
    A("")
    A("## 12. Premissas para o cálculo de ROI\n")
    A("| Premissa | Valor | Fonte (cliente disse, estimativa ou benchmark) |\n|---|---|---|")
    pr = e.get("premissas_roi", [])
    if pr:
        for x in pr:
            if not x.get("fonte"): AVISOS.append(f"Premissa de ROI '{x.get('premissa')}' sem fonte: marcada como sem fonte.")
            A(f"| {x.get('premissa','')} | {txt(x.get('valor'))} | {txt(x.get('fonte'), 'SEM FONTE')} |")
    else:
        A("| PENDENTE | PENDENTE | PENDENTE |")
        PERG_AUTO.append(dict(assunto="ROI", nao_claro="Não há premissas de custo da dor com fonte", pergunta="Quantas horas por semana, quantas pessoas, qual o custo da hora e quantos erros por mês?", assumimos="nada; a calculadora de ROI não sai sem premissas"))
    A("\nO custo da dor é a conta aberta (horas × custo da hora × 4,33, erros × custo do erro, multas), nunca um número solto. As premissas sem fonte ficam marcadas e não entram como dado do cliente.\n")
    A("## 13. Fora do escopo, premissas e riscos\n")
    for x in e.get("fora_do_escopo", []): A(f"- **Fora:** {x['item']}" + (f" — {x['motivo']}" if x.get("motivo") else ""))
    for x in e.get("premissas", []): A(f"- **Premissa:** {x}")
    for x in e.get("riscos", []): A(f"- **Risco:** {x}")
    A("")
    A("## 14. Perguntas que faltaram no diagnóstico (pauta do aprofundamento)\n")
    pergs = [dict(assunto=p.get("assunto", ""), nao_claro=p.get("o_que_nao_ficou_claro", ""), pergunta=p.get("pergunta", ""), assumimos=p.get("o_que_assumimos", "")) for p in e.get("perguntas", [])] + PERG_AUTO
    if pergs:
        A("| Assunto | O que não ficou claro | Pergunta | O que assumimos por enquanto |\n|---|---|---|---|")
        for p in pergs: A(f"| {p['assunto']} | {p['nao_claro']} | {p['pergunta']} | {p['assumimos']} |")
    else:
        A("Sem perguntas.")
    A("")
    A("## 15. Pontos em aberto\n")
    abertos = list(e.get("pontos_abertos", [])) + AVISOS + [
        "Tempo de campo entra no mapeamento (visitas, coleta, cronoanálise) e na análise crítica (+1 a 2 sem se a coleta não coube na imersão): são coisas diferentes e podem somar."]
    for a in abertos: A(f"- {a}")
    A("")
    A("## 16. Próximo passo e revisão\n")
    A("Ordem do fluxo: dimensionamento-pro → calculadora-roi-pro → reunião de Aprofundamento e ROI → precificacao-pro → proposta-pro → reunião de Proposta.\n")
    A("- **Antes de seguir:** o coordenador de negócios revisa este dimensionamento e as premissas de ROI; o gerente marca a data do aprofundamento." + (" Rota Sistema: rodar antes a skill dimensionamento-cce e colar a faixa e o preço provisório em `cce_dimensionamento`." if r.get("rota") == "Sistema" else ""))
    A("- **Opção A, preparar o aprofundamento:** skill `calculadora-roi-pro`. Precisa de: este dimensionamento revisado, premissas de ROI com fonte e o custo da dor com a conta aberta.")
    A("- **Opção B, depois do aprofundamento (ou se o cliente já validou):** skill `precificacao-pro`. Precisa de: perguntas respondidas, versão final aprovada e revisão do coordenador de negócios.")
    A("- Ao fim de cada reunião, marcar a data da próxima.")
    A("\n## Anexo: a conta\n")
    im = IMERSAO[r["imersao"]]
    A(f"- Mapeamento = o maior entre as semanas de trabalho divididas pelas frentes ({fmt(r['trab'])} ÷ {r['frentes']}) e as reuniões ÷ ritmo ({r['reun']} ÷ {fmt(r['r_map'])} × multiplicador do cenário), mais o campo do mapeamento ({fmt(r['campo_map'])}).")
    A(f"- Exploração = imersão ({im[0]}{'' if im[0] == im[1] else ' a ' + str(im[1])}) + mapeamento − 1 de sobreposição + análise crítica ({fmt(r['ana'])}) + campo da análise crítica ({r['campo_ana'][0]} a {r['campo_ana'][1]}). Brutos: " + " / ".join(fmt(round(x, 2)) for x in r["exp_raw"]) + " (otimista / provável / conservador); contratual = × (1 + folga), para cima.")
    A(f"- Construção = Problem Statement (0,5) + o maior entre (to-be {fmt(round(r['tobe'], 2))} + POP {fmt(r['pop'])}) e o artefato ({r['art'][0]} a {r['art'][1]} + {r['art'][2]} de uso assistido) + ferramentas da trilha ({fmt(r['ferr'])}). Brutos: " + " / ".join(fmt(round(x, 2)) for x in r["con_raw"]) + ".")
    return "\n".join(L) + "\n"

def doc_proposta(e, r):
    P = e.get("proposta", {}); L = []; A = L.append
    ps = e["problem_statement"]
    def kv(k, v):
        if v not in (None, ""): A(f"- {k}: {v}")
    A(f"# Proposta · {e['cliente']} · {P.get('data', '')}\n")
    A("## Meta")
    kv("cliente", e["cliente"]); kv("documento", "Proposta comercial"); kv("projeto", txt(P.get("titulo_capa")))
    kv("subtitulo", P.get("subtitulo_capa")); kv("local", P.get("local")); kv("data", P.get("data"))
    kv("equipe", txt(P.get("equipe"))); kv("variacao", P.get("variacao", "A")); kv("trilha", r["trilha"]); kv("notas", P.get("notas_capa"))
    kv("decisor", txt(P.get("decisor"))); kv("data_retorno", txt(P.get("data_retorno")))
    falas = (e.get("falas") or [])[:5]
    if falas:
        A("\n## Voz do cliente"); kv("titulo", P.get("titulo_voz"))
        for f_ in falas: A(f"- \"{f_['texto']}\" — {f_.get('quem','')}")
    A("\n## Problem Statement")
    kv("titulo", txt(P.get("titulo_problem")))
    kv("statement", txt(ps.get("statement")))
    f0 = (e.get("falas") or [{}])[0]
    if f0.get("texto"): kv("fala", f"\"{f0['texto']}\" — {f0.get('quem','')}")
    kv("quem_sofre", txt(P.get("quem_sofre_curto") or r["status_ps"]["quem_sofre"]["texto"]))
    kv("o_que_acontece", txt(P.get("o_que_acontece_curto") or r["status_ps"]["o_que_acontece_e_onde"]["texto"]))
    kv("como_saberemos", txt(P.get("como_saberemos_curto") or r["status_ps"]["como_saber_que_resolveu"]["texto"]))
    kv("impacto", txt(P.get("impacto_curto") or r["status_ps"]["quanto_custa_hoje"]["texto"]))
    kv("notas", P.get("notas_problem"))
    rs = P.get("resumo", {})
    A("\n## Resumo executivo")
    kv("titulo", txt(rs.get("titulo"))); kv("exploracao", txt(rs.get("exploracao"))); kv("construcao", txt(rs.get("construcao")))
    kv("resolucao", txt(rs.get("resolucao"))); kv("dor", txt(rs.get("dor"))); kv("resultado_esperado", txt(rs.get("resultado_esperado"))); kv("notas", rs.get("notas"))
    # opcionais: no máximo 3 no corpo da proposta (ordem padrão: causas, fluxo, ferramentas, por que agora)
    disp = {"causas": bool(e.get("causas")), "fluxo": bool(e.get("fluxo_atual")), "ferramentas": bool(e.get("ferramentas")), "por_que_agora": bool(e.get("por_que_agora"))}
    ordem = P.get("opcionais_prioridade", ["causas", "fluxo", "ferramentas", "por_que_agora"])
    usar = [o for o in ordem if disp.get(o)][:3]
    fora = [o for o in ordem if disp.get(o) and o not in usar]
    if fora: AVISOS.append(f"Proposta: opcionais que ficaram de fora do corpo (teto de 3): {', '.join(fora)}")
    pa = e.get("por_que_agora") if "por_que_agora" in usar else None
    if pa:
        A("\n## Por que agora")
        kv("titulo", txt(pa.get("titulo"))); kv("gancho", pa.get("gancho")); kv("consequencia", pa.get("consequencia")); kv("fonte", pa.get("fonte_externa")); kv("notas", pa.get("notas"))
    nd = 0
    if "fluxo" in usar:
        nd += 1; df = P.get("diagrama_fluxo", {})
        A(f"\n## Diagrama {nd}"); kv("tipo", "fluxo"); kv("titulo", txt(df.get("titulo"))); kv("subtitulo", df.get("subtitulo"))
        for c in ("retorno_de", "retorno_para", "retorno_texto", "desvio_de", "desvio_no", "desvio_texto", "nota", "notas"): kv(c, df.get(c))
        A("| no | area | destaque |\n| --- | --- | --- |")
        for x in e["fluxo_atual"][:6]: A(f"| {x.get('etapa','')} | {x.get('quem','')} | {'sim' if x.get('destaque') else 'não'} |")
    if "causas" in usar:
        nd += 1; dc = P.get("diagrama_causas", {})
        A(f"\n## Diagrama {nd}"); kv("tipo", "causas"); kv("titulo", txt(dc.get("titulo"))); kv("sintoma", txt(dc.get("sintoma"))); kv("notas", dc.get("notas"))
        A("| causa | evidencia |\n| --- | --- |")
        for x in e["causas"][:6]: A(f"| {x.get('causa','')} | {x.get('evidencia','')} |")
    if P.get("secoes_extra_md"):
        A("\n" + P["secoes_extra_md"].strip())
    fs = P.get("fases", {})
    A("\n## Fases"); kv("titulo", txt(fs.get("titulo"))); kv("notas", fs.get("notas"))
    A("| fase | o_cliente_recebe |\n| --- | --- |")
    for n in ("Exploração", "Construção", "Resolução"): A(f"| {n} | {txt(fs.get(n))} |")
    A("\n## Gestão da mudança\n| passo | quando | o_que_fazemos |\n| --- | --- | --- |")
    gm = {x.get("passo"): x for x in e.get("gestao_da_mudanca", [])}
    for p_ in PASSOS:
        x = gm.get(p_, {}); A(f"| {p_} | {txt(x.get('quando'))} | {txt(x.get('o_que_fazemos'))} |")
    if "ferramentas" in usar:
        A("\n## Ferramentas da trilha"); kv("titulo", txt(P.get("titulo_ferramentas")))
        A("| ferramenta | o_que_faz |\n| --- | --- |")
        for f in e["ferramentas"][:3]: A(f"| {f['ferramenta']} | {f['o_que_faz']} |")
    e1 = math.ceil(r["exp_p"]); c1 = math.ceil(r["exp_p"] + r["con_p"]); r1 = c1 + round(r["res_m"] * SEM_MES)
    marcos = P.get("marcos", {})
    A("\n## Cronograma"); kv("titulo", txt(P.get("titulo_cronograma")))
    A("| fase | inicio | fim | reunioes | marcos |\n| --- | --- | --- | --- | --- |")
    A(f"| Exploração | 0 | {e1} | {fmt(r['r_map'])} por semana no mapeamento, {fmt(r['r_dec'])} nas decisões | {marcos.get('Exploração', 'Mapa de Decisão')} |")
    A(f"| Construção | {e1} | {c1} | {fmt(r['r_dec'])} por semana | {marcos.get('Construção', 'Artefato de uso rodando')} |")
    A(f"| Resolução | {c1} | {r1} | 2 por semana no mês 1, depois quinzenal | {marcos.get('Resolução', 'Gestão da mudança concluída')} |")
    A("\n## Entregáveis"); kv("titulo", txt(P.get("titulo_entregaveis")))
    A("| fase | entregavel | criterio_de_aceite | artefato_de_uso |\n| --- | --- | --- | --- |")
    for x in e.get("entregaveis", []):
        A(f"| {x.get('fase','')} | {x.get('entregavel','')} | {txt(x.get('criterio_de_aceite'))} | {'sim' if x.get('artefato_de_uso') else 'não'} |")
    A("\n## Retorno de 60 dias"); kv("titulo", txt(P.get("titulo_retorno"))); kv("retorno_texto", P.get("retorno_texto"))
    A("| indicador | valor_de_partida | meta | como_medir | quem_mede |\n| --- | --- | --- | --- | --- |")
    for x in e.get("indicadores", [])[:3]:
        A(f"| {x.get('indicador','')} | {txt(x.get('valor_de_partida'))} | {txt(x.get('meta'))} | {txt(x.get('como_medir'))} | {txt(x.get('quem_mede'))} |")
    ind0 = (e.get("indicadores") or [{}])[0]
    for k in ("indicador", "valor_de_partida", "meta", "como_medir", "quem_mede"): kv(k, txt(ind0.get(k)))
    esc = P.get("escopo_opcoes", {})
    A("\n## Investimento"); kv("titulo", txt(P.get("titulo_investimento"))); kv("validade", txt(P.get("validade"))); kv("notas", P.get("notas_investimento"))
    A("| opcao | inclui | escopo | prazo | valor | parcelas | recomendada | mensalidade |\n| --- | --- | --- | --- | --- | --- | --- | --- |")
    for o in r["opcoes"]:
        A(f"| {o['opcao']} | {o['inclui']} | {'; '.join(esc.get(o['opcao'], [])) or 'PENDENTE'} | {o['prazo']} | PENDENTE | PENDENTE | {'sim' if o['rec'] else 'não'} |  |")
    for a in r["adic"]:
        A(f"- OPCIONAL | {a['nome']} | + {fmt(a['semanas'])} semanas | PENDENTE")
    A("\n## Fora do escopo"); kv("titulo", txt(P.get("titulo_fora")))
    for x in e.get("fora_do_escopo", []): A(f"- {x['item']}" + (f" | {x['motivo']}" if x.get("motivo") else ""))
    A("\n## Premissas")
    for x in e.get("premissas", []): A(f"- {x}")
    if r["rota"] == "Sistema":
        c = r["cce"]; sem = c.get("semanas") or {}
        if sem: A(f"- A construção do sistema é dimensionada pela CCE: {txt(sem.get('provavel'))} semanas (faixa de {txt(sem.get('otimista'))} a {txt(sem.get('conservador'))}) e preço provisório de {txt(c.get('preco_provisorio'))}, contratados juntos pela Conta Fluxo.")
        else: A("- A construção do sistema é dimensionada pela CCE: PENDENTE (rodar o dimensionamento de CCE antes de enviar).")
    pp = P.get("proximos_passos", {})
    A("\n## Próximos passos"); kv("titulo", pp.get("titulo") or "Próximos passos: **qual opção e quando começamos**")
    kv("decisao", "Qual das três opções e qual data de início?"); kv("validade", txt(P.get("validade"))); kv("notas", pp.get("notas"))
    A("| quando | passo | detalhe |\n| --- | --- | --- |")
    for x in pp.get("passos", [])[:4]: A(f"| {x.get('quando','')} | {x.get('passo','')} | {x.get('detalhe','')} |")
    for x in pp.get("precisamos", ["Escolher uma das três opções", "Definir a data de início"])[:4]: A(f"- PRECISAMOS | {x}")
    ct = P.get("contato", {})
    A(f"- CONTATO | {txt(ct.get('nome'))} | {('e-mail ' + ct['email']) if ct.get('email') else 'e-mail PENDENTE'} | {('telefone ' + ct['telefone']) if ct.get('telefone') else 'telefone PENDENTE'}")
    return "\n".join(L) + "\n"

def doc_cce(e, r):
    L = []; A = L.append
    sis = e.get("sistema", {})
    A(f"# [Briefing para a CCE] {e['projeto']}\n")
    A("Entrada da skill `dimensionamento-cce`, para dimensionar a construção do sistema (4ª marcha, Cruzeiro, ou trilha Sistema). Gerado pelo dimensionamento de PRO.\n")
    A("## O que pedimos à CCE\n")
    A(f"- Faixa de semanas (otimista, provável, conservador), jornadas confirmadas, preço provisório e perguntas, para a construção do sistema de **{e['cliente']}**.")
    A(f"- PRO entrega antes a especificação (Construção de PRO, {SISTEMA_REF[0]} a {SISTEMA_REF[1]} semanas, com o to-be como requisito). O dimensionamento da CCE parte da transcrição do diagnóstico e deste briefing; se a especificação já existir, usar como documento do cliente.")
    A("- Devolver para PRO: semanas (3 cenários), preço provisório e o que a CCE precisa perguntar. Preencher `cce_dimensionamento` no JSON do dimensionamento de PRO e rodar de novo.\n")
    A("## Contexto\n")
    for v in r["status_ps"].values():
        if v["texto"]: A(f"- {v['rot']}: {v['texto']} [{v['status']}]" + (f" — {v['origem']}" if v["origem"] else ""))
    A(f"- Trilha: {r['trilha']} · marcha: {MARCHA_NOME[r['marcha']]} · imersão: {IMERSAO_NOME[r['imersao']]}\n")
    A("## Fluxos no recorte (viram jornadas)\n")
    A("| Fluxo | Complexidade | Por quê |\n|---|---|---|")
    for f in r["fluxos"]: A(f"| {f['nome']} | {f['complexidade']} | {f.get('justificativa','—')} |")
    A("")
    for titulo, chave in (("Sistemas atuais e integrações citados", "integracoes"), ("Jornadas ou funcionalidades citadas pelo cliente", "jornadas"), ("Usuários", "usuarios"), ("Restrições (stack, infraestrutura, prazo)", "restricoes")):
        v = sis.get(chave)
        A(f"## {titulo}\n")
        if v:
            for x in (v if isinstance(v, list) else [v]): A(f"- {x}")
        else:
            A("- PENDENTE: não apareceu no diagnóstico; virar pergunta ao cliente.")
        A("")
    if e.get("falas"):
        A("## Falas do cliente\n")
        for f in e["falas"]: A(f"- \"{f['texto']}\" — {f.get('quem','')}")
        A("")
    return "\n".join(L) + "\n"

def nome_seguro(s):
    return re.sub(r"\s+", " ", re.sub(r"[^\w .\-]", "", s)).strip()

def resultado(e, r):
    return dict(cliente=e["cliente"], projeto=e["projeto"], trilha=r["trilha"], lentes=r["lentes"], marcha=r["marcha"], rota=r["rota"],
                consultores=r["cons"], exploracao_semanas=r["exp"], construcao_semanas=r["con"], resolucao_meses=r["res_m"],
                opcionais=[dict(nome=a["nome"], semanas=a["semanas"]) for a in r["adic"]],
                cce=r["cce"], parametros=e.get("parametros", {}), aprovado=False, regua="1.2")

def main():
    if len(sys.argv) < 2: sys.exit("uso: calcular.py entrada.json [--saida pasta]")
    e = json.load(open(sys.argv[1], encoding="utf-8"))
    r = calcular(e)
    if ERROS:
        for x in ERROS: print("ERRO:", x)
        sys.exit(1)
    print(f"Exploração {r['exp'][1]} sem · Construção {r['con'][1]} sem · Resolução {r['res_m']} meses · {r['cons']} consultores ativos (provável; otimista {r['exp'][0]}+{r['con'][0]}, conservador {r['exp'][2]}+{r['con'][2]})")
    if "--saida" in sys.argv:
        pasta = sys.argv[sys.argv.index("--saida") + 1]; os.makedirs(pasta, exist_ok=True)
        docs = [("Dimensionamento PRO", doc_dimensionamento), ("Estrutura da proposta", doc_proposta)]
        if r["rota"] == "Sistema": docs.append(("Briefing para a CCE", doc_cce))
        for pref, fn in docs:
            caminho = os.path.join(pasta, nome_seguro(f"{pref} - {e['cliente']}") + ".md")
            open(caminho, "w", encoding="utf-8").write(fn(e, r)); print("gerado:", caminho)
        cj = os.path.join(pasta, "resultado.json"); json.dump(resultado(e, r), open(cj, "w", encoding="utf-8"), ensure_ascii=False, indent=2); print("gerado:", cj)
    for a in AVISOS: print("AVISO:", a)

if __name__ == "__main__":
    main()
