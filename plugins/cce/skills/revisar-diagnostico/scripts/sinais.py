#!/usr/bin/env python3
"""Sinais objetivos de uma transcrição de reunião (Diagnóstico ou Aprofundamento).

Só conta o que dá para contar: quem falou quanto, perguntas, cobertura de critérios por léxico,
promessa de preço ou prazo, recapitulação, próximos passos. A leitura qualitativa é da skill (SKILL.md).
Léxico e limiares são PROVISÓRIOS (a validar com o usuário). Uso:
  python3 -I sinais.py transcricao.md --fluxo "Bruno,Camila,Me" --modo diagnostico [--json]
"""
import argparse, json, re, sys, unicodedata


def fold(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")


# critérios da ficha de qualificação → palavras que indicam que o assunto foi tratado
LEXICO = {
    "problema": ["problema", "dor ", "dificuldade", "gargalo", "bagunca", "demora", "reclama", "retrabalho", "perde ", "perdemos"],
    "impacto": ["prejuizo", "custa ", "custo de", "por mes", "por semana", "por dia", "reais", "% ", "horas por", "horas de", "faturamento caiu", "deixa de ganhar"],
    "prioridade": ["ate quando", "data limite", "precisa estar pronto", "prazo", "inauguracao", "temporada", "evento", "e urgente", "prioridade"],
    "decisores": ["quem decide", "decisao final", "quem aprova a contratacao", "socio", "diretoria", "quem mais participa", "quem assina", "conselho"],
    "orcamento": ["verba", "budget", "faixa de investimento", "quanto voces pretendem", "quanto pretendem investir", "valor previsto", "reservado para", "tem orcamento", "orcamento para isso", "orcamento reservado"],
}
PROMESSA = re.compile(r"(r\$\s*\d|\d+\s*(mil|k)\b|\b\d+\s*semanas?\b|\b\d+\s*mes(es)?\b|fica (em|por) (cerca|uns|aproximadamente)|desconto|parcel)", re.I)
RECAP = ["recapitular", "recapitulando", "deixa eu ver se entendi", "se eu entendi", "resumindo", "so confirmando", "entao o que a gente entendeu", "pra fechar o que a gente viu"]
PROXIMOS = ["proximo passo", "proximos passos", "combinado", "a gente te manda", "a gente envia", "vou enviar", "marcamos", "nova reuniao", "retorno ate", "te retorno"]
VALIDACAO = ["faz sentido", "e isso mesmo", "e isso", "ficou claro", "concorda", "validar", "ajustar", "mudaria", "falta alguma coisa", "tem algo que"]
FALA = re.compile(r"^\s*([A-Za-zÀ-ÿ][A-Za-zÀ-ÿ .'-]{0,40}):\s+(.*\S)\s*$")


def ler(texto):
    ini = texto.find("Transcript:")
    corpo = texto[ini + len("Transcript:"):] if ini >= 0 else texto
    falas = []
    for l in corpo.splitlines():
        m = FALA.match(l)
        if m and len(m.group(1).split()) <= 4:
            falas.append((m.group(1).strip(), m.group(2).strip()))
        elif falas and l.strip():
            falas[-1] = (falas[-1][0], falas[-1][1] + " " + l.strip())
    return falas


def analisar(falas, fluxo, modo="diagnostico"):
    lado = {n.strip().lower() for n in fluxo}
    def eh_fluxo(q): return q.lower() in lado or q.lower().split()[0] in lado
    palavras = {"fluxo": 0, "cliente": 0}
    por_quem = {}
    perguntas, abertas, fechadas, longas = [], 0, 0, 0
    promessas, recaps, proximos, valid = [], [], [], []
    cobertura = {k: [] for k in LEXICO}
    for q, t in falas:
        lado_q = "fluxo" if eh_fluxo(q) else "cliente"
        n = len(t.split())
        palavras[lado_q] += n
        por_quem[q] = por_quem.get(q, 0) + n
        f = fold(t)
        if lado_q == "fluxo":
            for frase in re.split(r"(?<=[.!?])\s+", t):
                if frase.endswith("?"):
                    perguntas.append(frase)
                    ff = fold(frase)
                    if re.match(r"^(como|o que|qual|quais|quem|quando|onde|por que|porque|me conta|conta|quanto|quantos|de que forma)", ff) or ff.startswith(("e como", "e o que", "e quem", "e quanto")):
                        abertas += 1
                    else:
                        fechadas += 1
            if n > 90:
                longas += 1
            m = PROMESSA.search(t)
            if m:
                promessas.append(t[max(0, m.start() - 50): m.end() + 50])
            if any(r in f for r in RECAP):
                recaps.append(t[:140])
            if any(r in f for r in VALIDACAO):
                valid.append(t[:100])
        if any(p in f for p in PROXIMOS):
            proximos.append((q, t[:120]))
        for crit, termos in LEXICO.items():
            if lado_q == "cliente" and any(x in f for x in termos) and len(cobertura[crit]) < 3:
                cobertura[crit].append((q, t[:140]))
    total = max(1, palavras["fluxo"] + palavras["cliente"])
    r = {
        "modo": modo,
        "palavras": palavras,
        "fala_cliente_pct": round(100 * palavras["cliente"] / total),
        "por_quem": por_quem,
        "perguntas": {"total": len(perguntas), "abertas": abertas, "fechadas": fechadas, "falas_longas_do_fluxo": longas},
        "cobertura": {k: {"tratado_pelo_cliente": bool(v), "trechos": v} for k, v in cobertura.items()},
        "promessas_de_preco_ou_prazo": promessas,
        "recapitulacao": bool(recaps), "recapitulacao_trechos": recaps[:2],
        "proximos_passos_combinados": bool(proximos),
        "pedidos_de_validacao": len(valid),
    }
    alertas = []
    if r["fala_cliente_pct"] < 50: alertas.append(f"o cliente falou só {r['fala_cliente_pct']}% das palavras (referência provisória: ≥ 50%)")
    if perguntas and abertas < len(perguntas) / 3: alertas.append("poucas perguntas abertas (provisório: ≥ 1 em cada 3)")
    if promessas and modo == "diagnostico": alertas.append("houve menção a preço ou prazo: conferir se foi só uma faixa de projetos semelhantes (permitida no playbook) e nunca preço fechado")
    if not recaps: alertas.append("sem recapitulação nas palavras do cliente")
    if not proximos: alertas.append("sem próximos passos combinados")
    faltam = [k for k, v in r["cobertura"].items() if not v["tratado_pelo_cliente"]]
    if faltam: alertas.append("critérios sem fala do cliente: " + ", ".join(faltam))
    if modo == "prototipo" and len(valid) < 3: alertas.append("poucos pedidos de validação do protótipo (provisório: ≥ 3)")
    r["alertas"] = alertas
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("arquivo")
    ap.add_argument("--fluxo", required=True, help="nomes do lado Fluxo, separados por vírgula (inclua Me)")
    ap.add_argument("--modo", choices=["diagnostico", "prototipo"], default="diagnostico")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    falas = ler(open(a.arquivo, encoding="utf8").read())
    if not falas:
        print("Nenhuma fala encontrada (esperado 'NOME: texto').", file=sys.stderr); sys.exit(2)
    r = analisar(falas, a.fluxo.split(","), a.modo)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2)); return
    print(f"Fala do cliente: {r['fala_cliente_pct']}% · perguntas do lado Fluxo: {r['perguntas']['total']} ({r['perguntas']['abertas']} abertas)")
    for k, v in r["cobertura"].items():
        print(f"  {k}: {'indício de fala do cliente' if v['tratado_pelo_cliente'] else 'SEM fala do cliente'}")
    print("Recapitulação:", "sim" if r["recapitulacao"] else "não", "· Próximos passos:", "sim" if r["proximos_passos_combinados"] else "não")
    for al in r["alertas"]: print("ALERTA:", al)

if __name__ == "__main__":
    main()
