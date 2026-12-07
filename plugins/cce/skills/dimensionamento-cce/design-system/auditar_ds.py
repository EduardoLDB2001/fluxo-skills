"""Auditoria do design system (inspirada no 'audit' de skills de design system): procura valores fixos que quebram o branding.
Uso: python -I -B design-system/auditar_ds.py   (sai com erro se achar cor fixa de marca no CSS)"""
import os, re, sys
aqui = os.path.dirname(os.path.abspath(__file__))
css = open(os.path.join(aqui, "ds.css"), encoding="utf8").read()
# neutros puros e sombras podem ser fixos; qualquer outro hex é marca "vazando"
permitidos = {"#fff", "#ffffff", "#000", "#0d0e12", "#3a3d46", "#0a0a0f", "#0007", "#0006", "#0005", "#0004", "#0008", "#0000001f"}
achados = sorted({h for h in re.findall(r"#[0-9a-fA-F]{3,8}\b", css) if h.lower() not in permitidos and not re.fullmatch(r"#[0-9a-f]{8}|#[0-9a-f]{4}", h.lower())})
semvar = re.findall(r"font-family:\s*(?!var|inherit)[^;]+", css)
print("Cores fixas fora da lista:", achados or "nenhuma")
print("font-family sem variável:", semvar or "nenhuma")
sys.path.insert(0, aqui)
import tokens
falhas = []
for nome, cor in (("clara", "#f2c94c"), ("escura", "#0b1f3a"), ("média", "#b5532c")):
    ok = tokens.luminancia(cor)
    on = tokens.sobre(cor)
    l1, l2 = sorted([ok, tokens.luminancia(on)], reverse=True)
    razao = (l1 + .05) / (l2 + .05)
    print(f"Contraste do texto sobre marca {nome} ({cor}): {razao:.1f}:1", "OK" if razao >= 4.5 else "ABAIXO de 4,5:1")
    if razao < 4.5:
        falhas.append(nome)
sys.exit(1 if (achados or semvar or falhas) else 0)
