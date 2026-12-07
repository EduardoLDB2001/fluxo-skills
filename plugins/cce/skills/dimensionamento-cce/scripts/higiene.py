#!/usr/bin/env python3
"""Higiene de confidencialidade da skill.

Dois controles, sem guardar no repositório as palavras nem os textos proibidos:

1. Termos proibidos: comparados por *hash* (SHA-256 truncado) de palavras e
   sequências de até 4 palavras, normalizadas (sem acento, minúsculas). Assim a
   lista não revela o que ela proíbe.
2. Trechos copiados: com `--referencia arquivo.pdf` (ou .md/.txt) compara o
   texto da skill com um material confidencial que fica FORA do repositório e
   acusa qualquer sequência de 8 palavras iguais.

Uso:
    python scripts/higiene.py                      # termos proibidos, na pasta da skill
    python scripts/higiene.py --raiz <pasta>       # outra pasta (ex.: o repositório inteiro)
    python scripts/higiene.py --referencia a.pdf b.pdf   # também compara trechos
Saída 0 = limpo; 1 = achou algo (mostra arquivo e linha, nunca o termo).
"""
import argparse
import hashlib
import os
import re
import subprocess
import sys
import unicodedata

JANELA = 8
TERMOS_HASH = {
    "286a3c612017ad1d",
    "2f5f3ba3e90bee1d",
    "38bb58be9cb42ef2",
    "409a55737b7ee85e",
    "455da2300300981e",
    "5d72436256ada538",
    "77a615d82b9e1bac",
    "85f7981dc3a00c65",
    "89601a2c41e3b6bc",
    "a3418631ddce958c",
    "a4c40551e868e20d",
    "a663a6e8a46ccc0d",
    "b1ece0f3fb4f7be0",
    "da1b31e7a871ab44",
    "e39456c14927ddcc",
    "e5961a16a7f5c200",
    "e5d6d5228e4c1da3",
    "e7ac827c27b0acaa",
    "ff31925c5078e7e1"
}
EXT = (".md", ".py", ".json", ".txt", ".html", ".css", ".js", ".yml", ".yaml", ".gitignore")
IGNORAR_DIRS = {"__pycache__", ".git", "node_modules"}


def palavras(texto):
    s = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    return re.findall(r"[a-z0-9]+", s)


def h(seq):
    return hashlib.sha256(" ".join(seq).encode()).hexdigest()[:16]


def arquivos(raiz):
    for dp, dn, fn in os.walk(raiz):
        dn[:] = [d for d in dn if d not in IGNORAR_DIRS]
        for f in fn:
            if f.endswith(EXT) or f in ("VERSION", ".gitignore"):
                yield os.path.join(dp, f)


def achados_termos_texto(texto):
    """Linhas (1-based) com termo proibido em `texto`."""
    linhas = []
    for n, linha in enumerate(texto.splitlines(), 1):
        w = palavras(linha)
        achou = False
        for i in range(len(w)):
            for k in range(1, 5):
                if i + k <= len(w) and h(w[i:i + k]) in TERMOS_HASH:
                    achou = True
        # quebras de linha no meio de uma sequência: junta com a linha seguinte
        if achou:
            linhas.append(n)
    return linhas


def texto_referencia(caminho):
    if caminho.lower().endswith(".pdf"):
        try:
            return subprocess.run(["pdftotext", "-layout", caminho, "-"], capture_output=True,
                                  text=True, timeout=60).stdout
        except (OSError, subprocess.SubprocessError):
            from pypdf import PdfReader  # type: ignore
            return "\n".join(p.extract_text() or "" for p in PdfReader(caminho).pages)
    return open(caminho, encoding="utf8", errors="replace").read()


def janelas_referencia(caminhos):
    conj = set()
    for c in caminhos:
        w = palavras(texto_referencia(c))
        for i in range(len(w) - JANELA + 1):
            conj.add(h(w[i:i + JANELA]))
    return conj


def verificar(raiz, referencias=(), mensagens_git=None):
    """Lista de (arquivo, linha, tipo). Vazia = limpo."""
    ref = janelas_referencia(referencias) if referencias else set()
    achados = []
    for caminho in arquivos(raiz):
        texto = open(caminho, encoding="utf8", errors="replace").read()
        rel = os.path.relpath(caminho, raiz)
        for n in achados_termos_texto(texto):
            achados.append((rel, n, "termo proibido"))
        if ref:
            linhas = texto.splitlines()
            w_todas = []
            for n, linha in enumerate(linhas, 1):
                for p in palavras(linha):
                    w_todas.append((p, n))
            vistos = set()
            for i in range(len(w_todas) - JANELA + 1):
                if h([p for p, _ in w_todas[i:i + JANELA]]) in ref:
                    n = w_todas[i][1]
                    if n not in vistos:
                        vistos.add(n)
                        achados.append((rel, n, "trecho igual ao material de referência"))
    for n, msg in enumerate(mensagens_git or [], 1):
        if achados_termos_texto(msg):
            achados.append(("mensagem de commit", n, "termo proibido"))
    return achados


def mensagens_commits(raiz):
    try:
        out = subprocess.run(["git", "-C", raiz, "log", "--format=%B%x00"], capture_output=True,
                             text=True, timeout=30)
        return [m for m in out.stdout.split("\x00") if m.strip()] if out.returncode == 0 else []
    except (OSError, subprocess.SubprocessError):
        return []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raiz", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    ap.add_argument("--referencia", nargs="*", default=[])
    a = ap.parse_args()
    raiz = os.path.abspath(a.raiz)
    achados = verificar(raiz, a.referencia, mensagens_commits(raiz))
    for arq, n, tipo in achados:
        print(f"HIGIENE  {arq}:{n}  {tipo}")
    if achados:
        print(f"{len(achados)} ocorrência(s). Reescrever na linguagem da Fluxo (ver terminologia.md).")
        sys.exit(1)
    print("Higiene OK: nenhum termo proibido" + (" nem trecho igual à referência." if a.referencia else "."))


if __name__ == "__main__":
    main()
