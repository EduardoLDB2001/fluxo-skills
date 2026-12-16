#!/usr/bin/env python3
"""Confere o PPT gerado: texto fora do canvas, caixas de texto sobrepostas, texto que não cabe na caixa,
palavra maior que a caixa. Uso: python3 qa_pptx.py proposta.pptx   (lista vazia = ok)"""
import sys
from pptx import Presentation
from pptx.util import Emu

PX = 914400 * 13.333 / 1920  # EMU por px do canvas 1920

def px(v): return v / PX

def main(path):
    prs = Presentation(path); probs = []
    for n, s in enumerate(prs.slides, 1):
        caixas = []
        for sh in s.shapes:
            if not sh.has_text_frame or len(sh.text_frame.text.strip()) <= 1: continue
            x, y, w, h = map(px, (sh.left, sh.top, sh.width, sh.height))
            tam = max((r.font.size.pt / 0.62 for p in sh.text_frame.paragraphs for r in p.runs if r.font.size), default=24)
            texto = sh.text_frame.text
            if x < -1 or y < -1 or x + w > 1921 or y + h > 1081:
                probs.append(f"slide {n}: caixa fora do canvas: '{texto[:40]}'")
            linhas = sum(max(1, -(-int(len(p.text) * tam * 0.6) // int(w))) for p in sh.text_frame.paragraphs)
            if linhas * tam * 1.25 > h + 8 and sh.name != "titulo":
                probs.append(f"slide {n}: texto não cabe na caixa ({linhas} linhas): '{texto[:40]}'")
            maior = max((len(t) for t in texto.split()), default=0)
            if maior * tam * 0.6 > w:
                probs.append(f"slide {n}: palavra maior que a caixa: '{texto[:40]}'")
            alt_real = min(h, linhas * tam * 1.25)
            caixas.append((x, y, w, alt_real, texto[:30]))
        for i in range(len(caixas)):
            for j in range(i + 1, len(caixas)):
                a, b = caixas[i], caixas[j]
                if a[0] < b[0] + b[2] - 4 and b[0] < a[0] + a[2] - 4 and a[1] < b[1] + b[3] - 4 and b[1] < a[1] + a[3] - 4:
                    probs.append(f"slide {n}: textos sobrepostos: '{a[4]}' e '{b[4]}'")
    for p in probs: print("QA:", p)
    if not probs: print("QA: nenhum problema encontrado")
    return 1 if probs else 0

if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit("uso: qa_pptx.py proposta.pptx")
    sys.exit(main(sys.argv[1]))
