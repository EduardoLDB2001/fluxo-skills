#!/usr/bin/env python3
"""Testes de sinais.py com as transcrições fictícias da skill dimensionamento-cce."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sinais

AQUI = os.path.dirname(os.path.abspath(__file__))
TM = os.path.normpath(os.path.join(AQUI, "..", "..", "dimensionamento-cce", "teste-manual"))
erros = []
def confere(nome, ok):
    print(("OK       " if ok else "FALHOU   ") + nome)
    if not ok: erros.append(nome)

def run(arq, modo="diagnostico"):
    return sinais.analisar(sinais.ler(open(os.path.join(TM, arq), encoding="utf8").read()), ["Bruno", "Camila", "Me"], modo)

r = run("transcricao-rota-certa-auto-center.md")
confere("Rota Certa: cliente fala mais da metade", r["fala_cliente_pct"] >= 50)
confere("Rota Certa: orçamento e decisores sem fala do cliente (como na ficha)", not r["cobertura"]["orcamento"]["tratado_pelo_cliente"] and not r["cobertura"]["decisores"]["tratado_pelo_cliente"])
confere("Rota Certa: problema com indício", r["cobertura"]["problema"]["tratado_pelo_cliente"])
confere("Rota Certa: sem promessa de preço ou prazo do lado Fluxo", r["promessas_de_preco_ou_prazo"] == [])
confere("Rota Certa: alerta de recapitulação ausente", any("recapitula" in a for a in r["alertas"]))
t = run("transcricao-trigo-e-cia.md")
confere("Trigo: detecta menção a preço ou prazo no Diagnóstico", len(t["promessas_de_preco_ou_prazo"]) > 0 and any("preço ou prazo" in a for a in t["alertas"]))
confere("Trigo: no modo protótipo a menção não gera alerta de preço", not any("preço ou prazo" in a for a in run("transcricao-trigo-e-cia.md", "prototipo")["alertas"]))
sint = [("Me", "Bom dia. Hoje não falamos de valor."), ("LEANDRO", "Perdemos 40 horas por semana no papel. O sócio decide, e temos verba reservada."),
        ("Me", "Então, para recapitular: 40 horas por semana, o sócio decide e há verba. Faz sentido? Próximos passos: te retorno até sexta.")]
s = sinais.analisar(sint, ["Me"])
confere("sintético: recapitulação, próximos passos e cobertura completa", s["recapitulacao"] and s["proximos_passos_combinados"] and all(v["tratado_pelo_cliente"] for k, v in s["cobertura"].items() if k != "prioridade"))
confere("fala do cliente lado Fluxo identificado por 'Me'", s["por_quem"]["Me"] > 0 and s["palavras"]["fluxo"] > 0)
print("\nTudo certo." if not erros else f"\n{len(erros)} falha(s).")
sys.exit(1 if erros else 0)
