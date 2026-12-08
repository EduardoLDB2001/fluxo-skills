#!/usr/bin/env python3
"""Simula condições de pagamento e payback sobre o preço do dimensionamento. PRÉVIA, a validar.

Uso:  python3 condicoes_pagamento.py proposta.json [--condicoes condicoes.json] [--porte pequeno|medio|grande] [--ponto min|medio|max]

- Preço: o mesmo de gerar_md.py (semanas × valor da semana cheia ou tranquila + margem pelo porte do cliente; o porte vem de
  cabecalho.porte_cliente ou de --porte). Sem porte, usa só o preço-base e avisa. --ponto escolhe min, médio (padrão) ou máx da faixa.
- Regras do playbook comercial: parcelas dentro do prazo do projeto; desconto só com gatilho (à vista, assinatura até data, escopo reduzido);
  nunca desconto no Aprofundamento. O script avisa quando uma condição fere uma regra.
- Condições: lidas de condicoes.json (exemplos, [aberto]); o script não tem número próprio.
- Payback: só se a ficha tiver `impacto.valor_mensal_reais` com origem; senão diz que não calcula (não inventa).
Mostra o que a Fluxo recebe líquido (desconto e taxa) e quando; não decide política comercial.
"""
import argparse, json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "scripts"))
import calcular_faixa as c  # noqa: E402
import gerar_md as g  # noqa: E402


def reais(v): return g.reais(v)


def simular(preco, cond):
    bruto = preco * (1 - cond["desconto_pct"])
    entrada = bruto * cond["entrada_pct"]
    resto = bruto - entrada
    n = cond["parcelas"]
    parcela = resto / n if n else 0.0
    liquido = bruto * (1 - cond["taxa_pct"])
    return {"bruto": bruto, "entrada": entrada, "parcela": parcela, "parcelas": n, "liquido": liquido,
            "custo_condicao": preco - liquido}


def payback(preco_cliente, valor_mensal):
    if not valor_mensal: return None
    return preco_cliente / valor_mensal


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("proposta")
    ap.add_argument("--condicoes", default=os.path.join(AQUI, "condicoes.json"))
    ap.add_argument("--porte", choices=["pequeno", "medio", "grande"], help="porte do cliente (padrão: cabecalho.porte_cliente)")
    ap.add_argument("--ponto", choices=["min", "medio", "max"], default="medio", help="ponto da faixa de margem do porte")
    a = ap.parse_args()
    d = json.load(open(a.proposta, encoding="utf8"))
    cfg = json.load(open(os.path.join(AQUI, "..", "scripts", "precificacao.json"), encoding="utf8"))
    ent = d["dimensionamento"]["entrada"]
    r = c.calcular(ent)
    venda = c.sprints(r["provavel"]) * c.SEMANAS_POR_SPRINT
    porte = a.porte or (d.get("cabecalho") or {}).get("porte_cliente")
    pr = g.precificar(r, venda, cfg, porte)
    preco = {"min": pr["total_min"], "medio": pr["total"], "max": pr["total_max"]}[a.ponto] if pr["margem"] else pr["subtotal"]
    meses = venda / 4.345  # semanas -> meses, para checar o prazo das parcelas
    cj = json.load(open(a.condicoes, encoding="utf8"))
    q = (d.get("qualificacao") or {}).get("impacto") or {}
    vm = q.get("valor_mensal_reais") if q.get("origem") else None
    print(f"# Condições de pagamento — {d['projeto']} (prévia, a validar)\n")
    print(f"Preço-base: {reais(pr['subtotal'])} · semanas a vender: {venda} (≈ {meses:.1f} meses)")
    if pr["margem"]:
        print(f"Margem do porte {pr['porte']} ({pr['margem'][0]:.0%} a {pr['margem'][1]:.0%}): {reais(pr['total_min'])} a {reais(pr['total_max'])}. Simulado no ponto **{a.ponto}**: {reais(preco)}.")
    else:
        print("**Porte do cliente não informado: simulando só com o preço-base, sem margem.** Informar o porte (pequeno, médio ou grande).")
    print("Condições: exemplos de condicoes.json, [aberto]; não são política da Fluxo. Valores de margem e preço por semana: decisão de Eduardo em 08/12/2026, a validar com Augusto.\n")
    print("| Condição | Entrada | Parcelas | Líquido para a Fluxo | Custo da condição |\n|---|---|---|---|---|")
    avisos = []
    for cond in cj["condicoes"]:
        s = simular(preco, cond)
        par = f"{s['parcelas']}× {reais(s['parcela'])}" if s["parcelas"] else "—"
        print(f"| {cond['nome']} | {reais(s['entrada'])} | {par} | {reais(s['liquido'])} | {reais(s['custo_condicao'])} |")
        if cond["parcelas"] > meses:
            avisos.append(f"{cond['nome']}: {cond['parcelas']} parcelas passam do prazo do projeto (≈ {meses:.1f} meses); o playbook pede parcelas dentro do prazo.")
        if cond["desconto_pct"] and not cond.get("gatilho"):
            avisos.append(f"{cond['nome']}: desconto de {cond['desconto_pct']:.0%} sem gatilho (à vista, assinatura até uma data ou escopo reduzido); o playbook não prevê desconto sem gatilho, e nunca no Aprofundamento.")
    for av in avisos:
        print(f"\n⚠️ {av}")
    pb = payback(preco, vm)
    print()
    if pb is None:
        print("Payback: não calculado. A ficha não tem impacto em reais por mês com origem do cliente; não vamos inventar. Pergunta para a próxima reunião: quanto esse problema custa por mês?")
    else:
        print(f"Payback: {pb:.1f} meses com o impacto de {reais(vm)} por mês dito pelo cliente ({q['origem']}). É estimativa do cliente, não promessa da Fluxo.")

if __name__ == "__main__":
    main()
