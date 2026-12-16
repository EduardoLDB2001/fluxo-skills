#!/usr/bin/env python3
"""Precifica as três opções de PRO pela régua v1.2 e escreve 'Preço e revisão - <cliente>.md'.
Só roda com o dimensionamento validado (--dimensionamento-aprovado). Entrada: resultado.json da skill dimensionamento-pro.
Uso: python3 precificar.py resultado.json --dimensionamento-aprovado --saida <pasta> [--estrutura "Estrutura da proposta - X.md"] [--valor 900] [--margem 0.10]
Piso: R$ 900 por consultor ativo por semana (piso real: nenhum desconto leva o valor efetivo abaixo dele). Margem opcional do coordenador de negócios e do gerente (recomendado 10%), somada sobre o valor por semana."""
import json, math, os, re, sys

SEM_MES = 4.33
EXPLORACAO_AVULSA = 1.5       # régua 7.3: valor semana +50%
RES_MES1, RES_DEMAIS = 1.5, 0.75   # régua 4.5: consultores-equivalentes
FAIXA = (25000, 45000)        # régua 7.3: faixa pré-alinhada de Exploração + Construção
PISO = 900.0                  # piso real por consultor ativo por semana (coordenação, 15/12/2026)
MARGEM_RECOMENDADA = 0.10

def cem(v): return int(math.ceil(v / 100.0 - 1e-9) * 100)
def dez(v): return int(math.ceil(v / 10.0 - 1e-9) * 10)
def brl(v): return "R$ " + f"{int(v):,}".replace(",", ".")
def meses(sem): return int(math.ceil(sem / SEM_MES - 1e-9))

def calcular(d, V, margem=0.0):
    base = V
    V = V * (1 + margem)
    cons, ep, cp, rm = d["consultores"], d["exploracao_semanas"][1], d["construcao_semanas"][1], d["resolucao_meses"]
    p_exp = cem(cons * ep * V * EXPLORACAO_AVULSA)
    p_ec = cem(cons * (ep + cp) * V)
    m1, mn = cem(RES_MES1 * SEM_MES * V), cem(RES_DEMAIS * SEM_MES * V)
    res = m1 + mn * (rm - 1)
    p_ecr = p_ec + res
    def parc(total, mes):
        n = mes + 1
        return n, dez(total / n)
    ops = []
    for nome, inclui, total, mes, rec, prazo in (
        ("Exploração", "Exploração completa (avulsa, valor semana +50%)", p_exp, meses(ep), False, f"{ep} semanas"),
        ("Construção", "Exploração + Construção", p_ec, meses(ep + cp), True, f"{ep + cp} semanas"),
        ("Resolução", "Exploração + Construção + Resolução", p_ecr, meses(ep + cp) + rm, False, f"{ep + cp} semanas + {rm} meses")):
        n, v = parc(total, mes)
        ops.append(dict(opcao=nome, inclui=inclui, total=total, meses=mes, n=n, parcela=v, rec=rec, prazo=prazo))
    adic = [dict(nome=a["nome"], semanas=a["semanas"], valor=cem(cons * a["semanas"] * V)) for a in d.get("opcionais", [])]
    return dict(ops=ops, m1=m1, mn=mn, res=res, adic=adic, cons=cons, ep=ep, cp=cp, rm=rm, V=V, base=base, margem=margem)

def doc(d, c):
    L = []; A = L.append
    V = c["V"]; cons = c["cons"]
    A(f"# [Preço e revisão] {d['projeto']}\n")
    A(f"**Cliente:** {d['cliente']} · **Dimensionamento:** validado (versão aprovada) · **Revisão:** **coordenador de negócios** (responsável por revisar o preço e a proposta antes de qualquer envio)\n")
    mg = c["margem"]
    if mg > 0: val = f"base {brl(c['base'])} + margem de {mg*100:.0f}% = **{brl(V)}**"
    else: val = f"**{brl(V)}** (piso), sem margem adicional (o coordenador de negócios e o gerente podem somar uma margem; recomendado {MARGEM_RECOMENDADA*100:.0f}%)"
    A(f"> Régua v1.2. Valor por consultor ativo por semana: {val}. O piso de {brl(PISO)} é real: nem o desconto aprovado pelo coordenador de negócios leva o valor efetivo abaixo dele. Todo desconto passa pelo coordenador de negócios.\n")
    A("## 1. Três opções\n")
    A("| Opção | Inclui | Prazo | Preço | Parcelamento (meses de execução + 1) |\n|---|---|---|---|---|")
    for o in c["ops"]:
        A(f"| {'**' + o['opcao'] + '** (recomendada)' if o['rec'] else o['opcao']} | {o['inclui']} | {o['prazo']} | {brl(o['total'])} | {o['n']} × {brl(o['parcela'])} ({o['meses']} meses de execução) |")
    A("")
    A("## 2. A conta aberta\n")
    A(f"- Exploração avulsa: {cons} consultores ativos × {c['ep']} semanas × {brl(V * EXPLORACAO_AVULSA)} (valor semana +50%) = {brl(c['ops'][0]['total'])}.")
    A(f"- Exploração + Construção: {cons} × {c['ep'] + c['cp']} semanas × {brl(V)} = {brl(c['ops'][1]['total'])}. Sem acréscimo.")
    A(f"- Resolução ({c['rm']} meses): mês 1 = 1,5 consultor-equivalente × 4,33 × {brl(V)} = {brl(c['m1'])}; cada mês seguinte = 0,75 × 4,33 × {brl(V)} = {brl(c['mn'])}. Total {brl(c['res'])}, igual para 2 ou 3 consultores. Cada mensalidade arredondada para cima em R$ 100.")
    A(f"- Exploração + Construção + Resolução = {brl(c['ops'][1]['total'])} + {brl(c['res'])} = {brl(c['ops'][2]['total'])}.")
    A("- Contam só os consultores ativos. O gerente e o coordenador de Customer Success não entram. Prazos em semanas contratuais inteiras; parcelas iguais, arredondadas para cima em R$ 10 (como no exemplo da régua).\n")
    if c["adic"]:
        A("## 3. Opcionais (fluxos citados e fora da prioridade)\n")
        A("| Opcional | Acréscimo de prazo | Acréscimo de preço |\n|---|---|---|")
        for a in c["adic"]: A(f"| {a['nome']} | {a['semanas']} semanas | {brl(a['valor'])} |")
        A("")
    A("## 4. Alertas\n")
    ec = c["ops"][1]["total"]
    A(f"- Faixa pré-alinhada para Exploração + Construção: R$ 25 a 45 mil. Esta proposta: {brl(ec)}" + (" (dentro da faixa)." if FAIXA[0] <= ec <= FAIXA[1] else " (**fora da faixa**; conferir recorte, equipe e valor por semana com a coordenação)."))
    A(f"- Piso: valor efetivo por consultor por semana {brl(V)} (mínimo {brl(PISO)}). Qualquer desconto negociado precisa manter o valor efetivo em {brl(PISO)} ou mais.")
    A("- Acima do piso quando a dor anual passar de 10 vezes o preço da opção, houver data marcada (CBS, fim da 6x1) ou o cliente for grande (régua 7.1).")
    if d["rota"] == "Sistema":
        cc = d.get("cce") or {}; sem = cc.get("semanas") or {}
        A("- **Rota Sistema:** o preço da construção do sistema vem da CCE e é tratado pela Conta Fluxo; não entra nesta conta. " + (f"Dimensionamento da CCE: {sem.get('provavel','PENDENTE')} semanas, preço provisório {cc.get('preco_provisorio','PENDENTE')}." if sem else "Dimensionamento da CCE PENDENTE."))
    else:
        A("- Se a Construção chegar à 4ª marcha sem previsão, parte do budget de PRO é remanejada internamente para a CCE; o cliente não vê a divisão e não paga a mais.")
    A("- Condição financeira do cliente: primeiro trocar o escopo (tirar a Resolução ou reduzir fluxos); depois balancear parcelas e desconto. Não usar a régua de R$ 5 mil por mês.\n")
    A("## 5. Checklist de revisão do coordenador de negócios\n")
    for x in ("Custo da dor com a conta aberta e premissas aceitas pelo cliente", "Problem Statement com indicador e meta", "Recorte: fluxos listados com complexidade",
              "Trilha, ferramentas e marcha coerentes com a dor", "Cronograma por fase, com reuniões e premissa de ritmo",
              f"Preço pela régua: consultores ativos ({cons}), piso ({brl(V)}), três opções (feito por esta skill, conferir)", "Fora de escopo e Conta Fluxo escritos",
              "Dono da mudança e Retorno de 60 dias definidos"): A(f"- [ ] {x}")
    A("\nNenhuma proposta sai sem esta revisão. O preço final só vale depois dela.")
    A("\n## 6. Próximo passo\n")
    A("Ordem do fluxo: dimensionamento-pro → calculadora-roi-pro → reunião de Aprofundamento e ROI → precificacao-pro → proposta-pro → reunião de Proposta.\n")
    A("- **Antes de seguir:** o coordenador de negócios revisa o preço pelo checklist acima.")
    A("- **Opção A (primeiro):** skill `calculadora-roi-pro` de novo, com o `preco` de cada opção, para o payback. Precisa de: preços calculados e premissas aceitas no aprofundamento.")
    A("- **Opção B:** skill `proposta-pro`. Precisa de: estrutura da proposta com o Investimento preenchido, revisão do coordenador de negócios feita, Problem Statement e custo da dor preenchidos, decisor e data de retorno definidos.")
    A("- Se o cliente pedir mudança de escopo: dimensionamento-pro e depois esta skill de novo.")
    return "\n".join(L) + "\n"

def patch_estrutura(path, c):
    t = open(path, encoding="utf-8").read()
    for o in c["ops"]:
        pad = re.compile(r"^(\| " + o["opcao"] + r" \|(?:[^|\n]*\|){3}) PENDENTE \| PENDENTE \|([^|\n]*)\|( *)\|$", re.M)
        men = f" {brl(c['m1'])} no mês 1; {brl(c['mn'])}/mês" if o["opcao"] == "Resolução" else ""
        t = pad.sub(lambda m: f"{m.group(1)} {brl(o['total'])} | {o['n']} × {brl(o['parcela'])} |{m.group(2)}|{men} |", t, count=1)
    for a in c["adic"]:
        t = re.sub(r"(- OPCIONAL \| " + re.escape(a["nome"]) + r" \| [^|\n]*\|) PENDENTE", lambda m: f"{m.group(1)} + {brl(a['valor'])}", t)
    open(path, "w", encoding="utf-8").write(t)

def main():
    a = sys.argv
    if len(a) < 2: sys.exit(__doc__)
    if "--dimensionamento-aprovado" not in a:
        sys.exit("PARADO: o preço só é calculado depois que o dimensionamento for validado (perguntas respondidas e versão aprovada, com revisão do coordenador de negócios). Confirme e rode de novo com --dimensionamento-aprovado.")
    d = json.load(open(a[1], encoding="utf-8"))
    V = float(a[a.index("--valor") + 1]) if "--valor" in a else float((d.get("parametros") or {}).get("valor_consultor_semana", PISO))
    margem = float(a[a.index("--margem") + 1]) if "--margem" in a else 0.0
    if margem < 0: sys.exit("PARADO: margem negativa seria desconto; o piso é real. Use --valor com o valor desejado (mínimo R$ 900).")
    if V * (1 + margem) < PISO - 1e-9:
        sys.exit(f"PARADO: o valor efetivo ({brl(V * (1 + margem))}) fica abaixo do piso real de {brl(PISO)} por consultor por semana. Nenhum desconto leva o preço abaixo do piso.")
    c = calcular(d, V, margem)
    for o in c["ops"]: print(f"{o['opcao']}: {brl(o['total'])} · {o['n']} × {brl(o['parcela'])}")
    if "--saida" in a:
        pasta = a[a.index("--saida") + 1]; os.makedirs(pasta, exist_ok=True)
        nome = re.sub(r"\s+", " ", re.sub(r"[^\w .\-]", "", f"Preço e revisão - {d['cliente']}")).strip() + ".md"
        open(os.path.join(pasta, nome), "w", encoding="utf-8").write(doc(d, c)); print("gerado:", os.path.join(pasta, nome))
    if "--estrutura" in a:
        patch_estrutura(a[a.index("--estrutura") + 1], c); print("Investimento atualizado em", a[a.index("--estrutura") + 1])

if __name__ == "__main__":
    main()
