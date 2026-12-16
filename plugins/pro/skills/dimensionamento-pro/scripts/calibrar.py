#!/usr/bin/env python3
"""Calibração da régua (seção 9). Entrada: JSON com a lista de projetos [{cliente, fases: {Exploração: {planejado, real}, Construção: {...}}, aditivos, reunioes_planejadas, reunioes_reais}].
Mostra a divergência por projeto e avisa se passou de 20% em dois projetos seguidos (revisar a pontuação antes dos prazos) e quando chega a 5 projetos (recalibrar).
Uso: python3 calibrar.py registro.json"""
import json, sys
def main():
    ps = json.load(open(sys.argv[1], encoding="utf-8")); anterior = False
    for p in ps:
        pl = sum(f["planejado"] for f in p["fases"].values()); re_ = sum(f["real"] for f in p["fases"].values()); d = (re_ - pl) / pl * 100
        print(f"{p['cliente']}: planejado {pl} sem, real {re_} sem, divergência {d:+.0f}%" + (f", aditivos: {p['aditivos']}" if p.get("aditivos") else ""))
        for n, f in p["fases"].items(): print(f"   {n}: {f['planejado']} → {f['real']}")
        anterior_ant, anterior = anterior, abs(d) > 20
        if anterior and anterior_ant: print("   ALERTA: mais de 20% em dois projetos seguidos: revisar a pontuação de complexidade antes dos prazos.")
    if len(ps) % 5 == 0 and ps: print(f"Recalibrar: {len(ps)} projetos registrados (tabela 3.2, folga e ritmo padrão).")
main()
