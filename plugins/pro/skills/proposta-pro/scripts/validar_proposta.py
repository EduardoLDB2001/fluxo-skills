#!/usr/bin/env python3
"""Valida o md de estrutura da proposta PRO antes de gerar o PPT.
Uso: python3 validar_proposta.py estrutura.md
Saída: BLOQUEIO (nao gerar), ERRO (campo obrigatorio ausente), PENDENTE (sai marcado no slide), AVISO.
Código de saída: 0 sem bloqueio nem erro; 1 caso contrário."""
import re, sys
from md_estrutura import parse, pendente

BLOQ, ERRO, PEND, AVISO = [], [], [], []

def kv_obrig(secoes, sec, chaves, rot):
    s = secoes.get(sec)
    if not s:
        ERRO.append(f"seção ausente: {rot}"); return
    for k in chaves:
        v = s["kv"].get(k)
        if v is None or v.strip() == "":
            ERRO.append(f"{rot}: falta '{k}'")
        elif pendente(v):
            PEND.append(f"{rot}: '{k}' pendente")

def main(path):
    t, S = parse(open(path, encoding="utf-8").read())
    kv_obrig(S, "meta", ["cliente", "projeto", "data", "variacao"], "Meta")
    if S.get("meta", {}).get("kv", {}).get("variacao", "A")[:1].upper() not in "ABCD":
        ERRO.append("Meta: 'variacao' deve ser A, B, C ou D")
    if pendente(S.get("meta", {}).get("kv", {}).get("decisor")):
        AVISO.append("Meta: falta o `decisor`. A proposta só é apresentada a quem decide; mapear o decisor e a data da reunião.")
    if pendente(S.get("meta", {}).get("kv", {}).get("data_retorno")):
        AVISO.append("Meta: falta `data_retorno`. Ao fim de cada reunião, marcar a data da próxima (vira nota do apresentador).")
    vz = S.get("voz_do_cliente", {}).get("itens", [])
    if vz and not 3 <= len(vz) <= 5: AVISO.append(f"Voz do cliente: {len(vz)} falas; o playbook pede de 3 a 5, literais e com fonte.")
    if vz and not all(" — " in x for x in vz): AVISO.append("Voz do cliente: toda fala precisa trazer quem falou (\" — nome, cargo\").")
    ps = S.get("problem_statement")
    if not ps:
        ERRO.append("seção ausente: Problem Statement")
    else:
        imp = ps["kv"].get("impacto")
        if pendente(imp):
            BLOQ.append("Problem Statement: falta o impacto da dor (custo em reais com a conta aberta, ou risco). Perguntar ao consultor; não gerar.")
        if pendente(ps["kv"].get("statement")):
            BLOQ.append("Problem Statement: falta a frase principal (statement). Perguntar ao consultor; não gerar.")
        for k in ("quem_sofre", "o_que_acontece", "como_saberemos"):
            if pendente(ps["kv"].get(k)):
                (ERRO if k not in ps["kv"] else PEND).append(f"Problem Statement: '{k}' ausente ou pendente")
        if pendente(ps["kv"].get("fala")):
            AVISO.append("Problem Statement: sem fala literal do cliente; o slide sai sem fala")
        elif " — " not in ps["kv"]["fala"] and " - " not in ps["kv"]["fala"]:
            AVISO.append("Problem Statement: a fala não traz fonte (quem, cargo)")
    kv_obrig(S, "resumo_executivo", ["exploracao", "construcao", "resolucao", "resultado_esperado"], "Resumo executivo")
    f = S.get("fases", {}).get("linhas", [])
    if len(f) != 3:
        ERRO.append(f"Fases: esperadas 3 linhas (Exploração, Construção, Resolução), achei {len(f)}")
    c = S.get("cronograma", {}).get("linhas", [])
    if len(c) != 3:
        ERRO.append(f"Cronograma: esperadas 3 linhas, achei {len(c)}")
    for r in c:
        for k in ("inicio", "fim"):
            if not re.fullmatch(r"\d+", r.get(k, "")):
                ERRO.append(f"Cronograma: '{k}' deve ser número de semana na fase {r.get('fase','?')}")
    if c and not any("mudan" in (r.get("marcos", "") + r.get("fase", "")).lower() for r in c):
        AVISO.append("Cronograma: nenhuma menção a gestão da mudança como marco da Resolução")
    e = S.get("entregaveis", {}).get("linhas", [])
    if not e:
        ERRO.append("Entregáveis: tabela ausente")
    for r in e:
        if pendente(r.get("criterio_de_aceite")):
            PEND.append(f"Entregável '{r.get('entregavel','?')}': critério de aceite pendente")
    kv_obrig(S, "retorno_de_60_dias", ["indicador", "como_medir", "quem_mede"], "Retorno de 60 dias")
    inv = S.get("investimento", {}).get("linhas", [])
    if len(inv) != 3:
        ERRO.append(f"Investimento: esperadas 3 opções, achei {len(inv)}")
    for r in inv:
        for k in ("valor", "prazo", "parcelas"):
            if pendente(r.get(k)):
                PEND.append(f"Investimento '{r.get('opcao','?')}': '{k}' pendente (vem do dimensionamento ou do consultor)")
        p = r.get("parcelas", "")
        if re.fullmatch(r"\d+(/\d+)*", p) and sum(map(int, p.split("/"))) != 100:
            ERRO.append(f"Investimento '{r.get('opcao','?')}': parcelas {p} não somam 100")
    nomes = [r.get("opcao", "").strip().lower() for r in inv]
    if inv and nomes != ["exploração", "construção", "resolução"]:
        AVISO.append(f"Investimento: as opções devem se chamar Exploração, Construção e Resolução, nessa ordem (achei: {', '.join(r.get('opcao','?') for r in inv)})")
    rec = [r.get("opcao", "?") for r in inv if r.get("recomendada", "").lower().startswith("s")]
    if inv and rec and rec[0].strip().lower() != "construção":
        AVISO.append(f"Investimento: a recomendada é '{rec[0]}'; o padrão recomenda a Construção. Confirmar com o consultor")
    gm = S.get("gestao_da_mudanca")
    if not gm:
        AVISO.append("Gestão da mudança: seção ausente; o slide de fases sai sem os 5 passos (entender por que mudar, querer mudar, saber como, conseguir fazer, manter)")
    elif len(gm["linhas"]) != 5:
        ERRO.append(f"Gestão da mudança: esperados 5 passos, achei {len(gm['linhas'])}")
    else:
        for r in gm["linhas"]:
            if pendente(r.get("o_que_fazemos")):
                PEND.append(f"Gestão da mudança '{r.get('passo','?')}': o que fazemos pendente")
    if not S.get("fora_do_escopo", {}).get("itens"):
        ERRO.append("Fora do escopo: lista ausente")
    kv_obrig(S, "proximos_passos", ["decisao"], "Próximos passos")
    pp = S.get("proximos_passos", {"kv": {}, "itens": [], "linhas": []})
    if not pp["kv"].get("contato") and not any(i.upper().startswith("CONTATO | ") for i in pp["itens"]):
        ERRO.append("Próximos passos: falta o contato (kv 'contato' ou item 'CONTATO | nome | e-mail | telefone')")
    for i in pp["itens"]:
        if "PENDENTE" in i.upper():
            PEND.append(f"Próximos passos: '{i}'")
    if not pp["linhas"]:
        AVISO.append("Próximos passos: sem tabela 'quando | passo | detalhe'; o lado esquerdo do fechamento sai vazio")
    for nome, sec in S.items():
        if nome not in ("investimento",) and re.search(r"desconto|taxa de cart|boleto|parcelad", " ".join(sec["itens"] + list(sec["kv"].values())), re.I):
            AVISO.append(f"{sec['nome']}: condição comercial fora do slide de Investimento")
        tit = sec["kv"].get("titulo")
        if tit is not None and len(tit.split()) < 4:
            AVISO.append(f"{sec['nome']}: título curto demais; use frase com conclusão")
    vicios = r"alavanc|destrav|jornada|ecossistema|mover o ponteiro|dever de casa|na pr[aá]tica|de verdade|crucial|robust|\bn[aã]o [eé] [^.]{1,40}, [eé]\b"
    for nome, sec in S.items():
        for v in list(sec["kv"].values()) + sec["itens"] + [x for l in sec["linhas"] for x in l.values()]:
            m = re.search(vicios, v, re.I)
            if m:
                AVISO.append(f"{sec['nome']}: vício de linguagem ('{m.group(0)}'); reescrever conforme references/visual/linguagem.md")
                break
    if not any(sec["kv"].get("notas") for sec in S.values()):
        AVISO.append("Nenhuma seção traz 'notas' próprias: o gerador usa as notas padrão do apresentador (playbook, reunião 3). Personalize com o linguajar do cliente.")
    # rodapé: só fonte externa, declarada no slide
    for nome, sec in S.items():
        f = sec["kv"].get("fonte", "")
        if f and re.search(r"reuni[aã]o|diagn[oó]stico|dimensionamento|transcri", f, re.I):
            AVISO.append(f"{sec['nome']}: fonte '{f[:50]}' não é externa; o rodapé só leva fonte externa (CRM, pesquisa, base pública). Tirar")
    # capa: subtítulo não repete o título
    m = S.get("meta", {}).get("kv", {})
    pal = lambda x: {w for w in re.findall(r"\w{4,}", (x or "").lower())}
    a, b = pal(m.get("projeto")), pal(m.get("subtitulo"))
    if a and b and len(a & b) / max(1, min(len(a), len(b))) >= 0.5:
        ERRO.append(f"Capa: o subtítulo repete o título ({', '.join(sorted(a & b))}); o subtítulo traz o que o título não diz (cliente, recorte, período)")
    # textos que descrevem o slide em vez de falar com o cliente
    meta_txt = r"em uma p[aá]gina|neste slide|este slide|resumo executivo|vis[aã]o geral do|escopo, fases e resultado"
    for nome, sec in S.items():
        st = sec["kv"].get("subtitulo", "")
        if re.search(meta_txt, st, re.I):
            ERRO.append(f"{sec['nome']}: subtítulo descreve o slide ('{st[:50]}'); escrever o recorte para o cliente ou tirar")
    # sintaxe: expressões encurtadas
    todos = [(sec["nome"], v) for sec in S.values() for v in list(sec["kv"].values()) + sec["itens"] + [x for l in sec["linhas"] for x in l.values()]]
    for nm, v in todos:
        if re.search(r"pequenas e m[eé]dias(?!\s+(empresas|ind[uú]strias|companhias|neg[oó]cios))", v, re.I):
            ERRO.append(f"{nm}: 'pequenas e médias' sem o substantivo ('{v[:60]}'); escrever 'pequenas e médias empresas'")
            break
    for nm, v in todos:
        if re.search(r"\b(o|a|do|da|ao|à|pelo|pela) (s[oó]cio|diretor|diretora|gerente|dono|dona)\b", v, re.I):
            AVISO.append(f"{nm}: pessoa chamada pelo cargo no singular ('{v[:60]}'); usar o nome de quem falou (cargo só no plural, para grupo)")
            break
    # critério de aceite: indicador com meta calculável
    for r in S.get("entregaveis", {"linhas": []})["linhas"]:
        c = r.get("criterio_de_aceite", "")
        if pendente(c): continue
        if not re.search(r"\d", c) or re.fullmatch(r"\s*(aprovad|validad|aceit)\w*.*", c, re.I) and not re.search(r"\d", c):
            ERRO.append(f"Entregáveis '{r.get('entregavel','?')}': critério '{c[:50]}' não é calculável; escrever indicador com meta (número, % ou prazo), ex.: 'usado em 80% dos pedidos novos na semana 2'")
    for nome, sec in S.items():
        tt = sec["kv"].get("titulo", "")
        if len(tt) > 120:
            AVISO.append(f"{sec['nome']}: título passa de 2 linhas; encurtar")
    corpo = 9 + sum(1 for k in ("por_que_agora", "ferramentas_da_trilha", "case") if k in S and S[k]["kv"] and not all(pendente(v) for v in S[k]["kv"].values()))
    if corpo > 12:
        AVISO.append(f"{corpo} slides no corpo; o teto é 12 sem a capa")
    for tag, lst in (("BLOQUEIO", BLOQ), ("ERRO", ERRO), ("PENDENTE", PEND), ("AVISO", AVISO)):
        for m in lst:
            print(f"{tag}: {m}")
    if not (BLOQ or ERRO or PEND or AVISO):
        print("OK: nenhum problema encontrado")
    return 1 if (BLOQ or ERRO) else 0

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("uso: validar_proposta.py estrutura.md")
    sys.exit(main(sys.argv[1]))
