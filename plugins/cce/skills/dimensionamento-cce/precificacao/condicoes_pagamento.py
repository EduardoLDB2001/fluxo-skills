#!/usr/bin/env python3
"""Simula condições de pagamento e payback sobre o preço do dimensionamento. PRÉVIA, a validar.

Uso:  python3 condicoes_pagamento.py proposta.json [--condicoes condicoes.json] [--margem 0.2]

- Preço: o mesmo de gerar_md.py (fases × custo semanal × markup). Com --margem aplica a margem de preço sugerida pelo score.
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
    ap.add_argument("--margem", type=float, default=0.0, help="margem de preço (ex.: 0.2 = +20%%)")
    a = ap.parse_args()
    d = json.load(open(a.proposta, encoding="utf8"))
    cfg = json.load(open(os.path.join(AQUI, "..", "scripts", "precificacao.json"), encoding="utf8"))
    ent = d["dimensionamento"]["entrada"]
    r = c.calcular(ent)
    venda = c.sprints(r["provavel"]) * c.SEMANAS_POR_SPRINT
    preco = g.precificar(r, venda, cfg)["total"] * (1 + a.margem)
    cj = json.load(open(a.condicoes, encoding="utf8"))
    q = (d.get("qualificacao") or {}).get("impacto") or {}
    vm = q.get("valor_mensal_reais") if q.get("origem") else None
    print(f"# Condições de pagamento — {d['projeto']} (prévia, a validar)\n")
    print(f"Preço provisório: {reais(preco)}" + (f" (com margem de +{a.margem:.0%})" if a.margem else "") + f" · semanas a vender: {venda}")
    print("Condições: exemplos de condicoes.json, [aberto]; não são política da Fluxo.\n")
    print("| Condição | Entrada | Parcelas | Líquido para a Fluxo | Custo da condição |\n|---|---|---|---|---|")
    for cond in cj["condicoes"]:
        s = simular(preco, cond)
        par = f"{s['parcelas']}× {reais(s['parcela'])}" if s["parcelas"] else "—"
        print(f"| {cond['nome']} | {reais(s['entrada'])} | {par} | {reais(s['liquido'])} | {reais(s['custo_condicao'])} |")
    pb = payback(preco, vm)
    print()
    if pb is None:
        print("Payback: não calculado. A ficha não tem impacto em reais por mês com origem do cliente; não vamos inventar. Pergunta para a próxima reunião: quanto esse problema custa por mês?")
    else:
        print(f"Payback: {pb:.1f} meses com o impacto de {reais(vm)} por mês dito pelo cliente ({q['origem']}). É estimativa do cliente, não promessa da Fluxo.")

if __name__ == "__main__":
    main()
