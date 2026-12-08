#!/usr/bin/env python3
"""Valida um markdown de dimensionamento contra o contrato v2 (contrato-md.md).

Serve para quem consome o arquivo (skill de proposta, roteiro do protótipo, requisitos, atualização pós-protótipo): antes de ler,
confira que o contrato é o esperado e que as seções obrigatórias existem. Uso:
    python validar_md.py "[Dimensionamento CCE] Projeto.md"      # sai com código 1 se algo faltar
Também importável: `validar(texto)` devolve a lista de erros.
"""
import re
import sys

CONTRATO_ESPERADO = "2"
# Seções obrigatórias (o número varia; vale o título). O markdown de rejeição tem contrato próprio e não passa por aqui.
OBRIGATORIAS = [
    "Scorecard de qualificação e decisão de avanço",
    "Checklist técnico",
    "Perguntas para o cliente",
    "Mensagem para o revisor de CCE",
    "Anexo — Memória do dimensionamento",
]


def contrato(texto):
    m = re.search(r"<!-- contrato-md: v(\d+) · skill ([\w.\-]+) -->", texto)
    return (m.group(1), m.group(2)) if m else (None, None)


def secoes(texto):
    return [re.sub(r"^\d+\.\s*", "", t).strip() for t in re.findall(r"^## (.+)$", texto, flags=re.M)]


def validar(texto):
    erros = []
    v, _ = contrato(texto)
    if v is None:
        erros.append("sem a marca de contrato (<!-- contrato-md: vN · skill ... -->) no fim do arquivo")
    elif v != CONTRATO_ESPERADO:
        erros.append(f"contrato v{v}, esperado v{CONTRATO_ESPERADO}: conferir contrato-md.md antes de ler")
    if not re.match(r"# .+", texto):
        erros.append("primeira linha não é o título do projeto (# Projeto)")
    if not re.search(r"^\*\*Status:\*\* ", texto, flags=re.M):
        erros.append("falta a linha **Status:**")
    if not re.search(r"^\*\*(Prazo recomendado|Faixa indicativa)", texto.replace("> ", ""), flags=re.M) and "Faixa indicativa" not in texto:
        erros.append("falta o prazo ou a faixa indicativa")
    titulos = secoes(texto)
    for o in OBRIGATORIAS:
        if not any(t.startswith(o) for t in titulos):
            erros.append(f"falta a seção '{o}'")
    return erros


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    erros = validar(open(sys.argv[1], encoding="utf8").read())
    for e in erros:
        print("CONTRATO:", e)
    print("Contrato v%s: %s" % (CONTRATO_ESPERADO, "ok" if not erros else f"{len(erros)} problema(s)"))
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
