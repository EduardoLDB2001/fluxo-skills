#!/usr/bin/env python3
"""Confere o markdown de pré-diagnóstico: seções, marcas de origem e números sem fonte."""
import re, sys

SECOES = ["## Resumo", "## O que é público sobre a empresa", "## Hipóteses de gargalo", "## Cases e referências",
          "## Benchmarks", "## Perguntas do Diagnóstico", "## Roteiro da reunião", "## O que não foi possível acessar"]


def validar(md):
    erros = []
    linhas = md.splitlines()
    if not linhas or not linhas[0].startswith("# Pré-diagnóstico — "):
        erros.append("título: deve começar com '# Pré-diagnóstico — {empresa}'")
    pos = -1
    for s in SECOES:
        i = next((k for k, l in enumerate(linhas) if l.strip() == s), -1)
        if i < 0:
            erros.append(f"seção ausente: {s}")
        elif i < pos:
            erros.append(f"seção fora de ordem: {s}")
        else:
            pos = i
    if "<!-- pre-diagnostico: v1 -->" not in md:
        erros.append("rodapé: falta <!-- pre-diagnostico: v1 -->")

    def corpo(titulo):
        ini = next((k for k, l in enumerate(linhas) if l.strip() == titulo), None)
        if ini is None:
            return []
        out = []
        for l in linhas[ini + 1:]:
            if l.startswith("## "):
                break
            out.append(l)
        return out

    for titulo in ("## O que é público sobre a empresa", "## Benchmarks", "## Cases e referências"):
        for l in corpo(titulo):
            if l.lstrip().startswith(("-", "*")) and "(fonte:" not in l:
                erros.append(f"sem fonte em '{titulo[3:]}': {l.strip()[:70]}")
            if l.lstrip().startswith(("-", "*")) and "[público]" not in l and "[hipótese]" not in l:
                erros.append(f"sem marca [público]/[hipótese] em '{titulo[3:]}': {l.strip()[:70]}")
    for l in corpo("## Hipóteses de gargalo"):
        if l.lstrip().startswith(("-", "*", "1", "2", "3", "4", "5")) and "[hipótese]" not in l:
            erros.append(f"hipótese sem marca [hipótese]: {l.strip()[:70]}")
    perg = "\n".join(corpo("## Perguntas do Diagnóstico")).lower()
    for crit in ("problema", "impacto", "prioridade", "decisor", "orçamento"):
        if crit not in perg:
            erros.append(f"perguntas: falta o critério '{crit}'")
    if re.search(r"R\$\s*\d|\b\d+\s*semanas?\b", "\n".join(corpo("## Roteiro da reunião"))):
        erros.append("roteiro: não prometer preço nem prazo no Diagnóstico")
    return erros


if __name__ == "__main__":
    erros = validar(open(sys.argv[1], encoding="utf8").read())
    for e in erros:
        print("PROBLEMA:", e)
    print("Pré-diagnóstico v1: " + ("ok" if not erros else f"{len(erros)} problema(s)"))
    sys.exit(1 if erros else 0)
