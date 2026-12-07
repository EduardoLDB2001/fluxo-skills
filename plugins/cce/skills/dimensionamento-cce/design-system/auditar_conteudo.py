"""Linter anti-slop do CONTEÚDO das telas (complementa auditar_ds.py, que olha o CSS).
Procura o que faz um protótipo parecer feito por IA: texto de enchimento, nomes e números genéricos, clichê de marketing,
emoji, exclamação demais, preço redondo, lista sem variedade e idioma errado.
Uso:  python -I -B design-system/auditar_conteudo.py proposta.json     (sai com 1 se achar problema bloqueante)
Também chamado por scripts/gerar_prototipo.py, que só avisa (não bloqueia a geração).
"""
import json
import re
import sys

EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐⬆✅❌⏰⌛]")
PLACEHOLDER = ("lorem", "ipsum", "item 1", "item 2", "produto 1", "produto 2", "usuário 1", "usuario 1", "cliente 1", "exemplo de", "texto aqui",
               "nome do cliente", "nome do produto", "descrição aqui", "descricao aqui", "xxx", "todo", "a definir", "em breve", "placeholder", "teste 1")
NOMES_GENERICOS = ("joão silva", "joao silva", "maria silva", "maria santos", "josé silva", "jose silva", "joão da silva", "john doe", "jane doe",
                   "fulano", "beltrano", "usuário teste", "usuario teste", "cliente teste", "admin admin")
CLICHES = ("bem-vindo", "bem vindo", "descubra", "revolucion", "transforme", "potencialize", "turbine", "experiência única", "experiencia unica",
           "soluções inovadoras", "solucoes inovadoras", "solução inovadora", "tudo em um só lugar", "tudo em um so lugar", "sem complicação", "sem complicacao",
           "de forma simples e rápida", "de forma simples e rapida", "o futuro d", "next level", "seamless", "unlock", "elevate", "powered by", "ao seu alcance",
           "na palma da mão", "na palma da mao", "gerencie com facilidade", "simplifique")
INGLES = ("dashboard", "settings", "overview", "submit", "sign in", "log in", "welcome", "save changes", "my account", "orders", "profile", "home page")
COLUNAS_CATEGORIA = ("loja", "unidade", "filial", "categoria", "região", "regiao", "bairro", "setor", "tipo", "equipe", "turma", "sala")
CAMPOS_TEXTO = {"titulo", "detalhe", "texto", "subtitulo", "rotulo", "valor", "delta", "status", "etiqueta", "mensagem", "legenda", "placeholder"}


def _strings(o, caminho=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from _strings(v, f"{caminho}.{k}" if caminho else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from _strings(v, f"{caminho}[{i}]")
    elif isinstance(o, str):
        yield caminho, o


def _telas(d):
    if isinstance(d, list):
        return d
    for chave in ("telas",):
        if isinstance(d.get(chave), list):
            return d[chave]
    pb = d.get("prototipo_briefing") or {}
    t = pb.get("telas") if isinstance(pb, dict) else None
    return t if isinstance(t, list) and t and isinstance(t[0], dict) else []


def _valores(telas, chaves):
    out = []
    for t in telas:
        for caminho, s in _strings(t):
            if caminho.rsplit(".", 1)[-1].split("[")[0] in chaves:
                out.append(s)
    return out


def auditar(telas, nome_negocio=""):
    """Devolve lista de (gravidade, tela, mensagem). gravidade: 'bloqueia' ou 'aviso'."""
    ach = []
    todos = []
    for t in telas:
        tid = t.get("titulo") or t.get("id") or "?"
        textos = [(c, s) for c, s in _strings(t) if c.rsplit(".", 1)[-1].split("[")[0] in CAMPOS_TEXTO or c.endswith("]")]
        todos += [s for _, s in textos]
        excl = 0
        for c, s in textos:
            baixo = s.lower()
            if EMOJI.search(s):
                ach.append(("bloqueia", tid, f"emoji em '{s[:30]}': usar ícone do sistema"))
            if any(re.search(rf"(?<!\w){re.escape(p)}(?!\w)", baixo) for p in PLACEHOLDER) and c.rsplit(".", 1)[-1] not in ("mensagem",):
                ach.append(("bloqueia", tid, f"texto de enchimento em '{s[:40]}': trocar por dado real do negócio"))
            if any(n in baixo for n in NOMES_GENERICOS):
                ach.append(("bloqueia", tid, f"nome genérico '{s[:40]}': usar nome plausível da região e do porte do cliente"))
            if any(cl in baixo for cl in CLICHES):
                ach.append(("aviso", tid, f"clichê de marketing em '{s[:50]}': escrever como o cliente fala"))
            if any(re.search(rf"\b{re.escape(w)}\b", baixo) for w in INGLES):
                ach.append(("aviso", tid, f"termo em inglês em '{s[:40]}': interface em português"))
            if re.search(r"R\$\s?\d+\.\d{2}\b|(?<![R\w])\$\s?\d", s):
                ach.append(("aviso", tid, f"moeda fora do padrão brasileiro em '{s[:30]}' (usar R$ 98,00)"))
            excl += s.count("!")
        if excl > 1:
            ach.append(("aviso", tid, f"{excl} exclamações na tela: tom de produto é sóbrio, no máximo uma"))
        tem_abas = any(b.get("tipo") == "abas" for b in t.get("blocos", []))
        for b in t.get("blocos", []):
            if b.get("tipo") == "tabela":
                cols = [str(c).lower() for c in b.get("colunas", [])]
                for ci, cn in enumerate(cols):
                    if cn in COLUNAS_CATEGORIA:
                        vals = {str(l[ci]) for l in b.get("linhas", []) if ci < len(l)}
                        if len(vals) >= 2 and not tem_abas and not (set(map(str, b.get("filtros", []))) & vals):
                            ach.append(("aviso", tid, f"tabela com mais de uma '{cn}' ({', '.join(sorted(vals)[:3])}) sem filtro: usar `filtros` ou um bloco `abas`"))
            if b.get("tipo") in ("lista", "grade", "kanban") and not tem_abas:
                its = b.get("itens", []) if b.get("tipo") != "kanban" else [x for c in b.get("colunas", []) for x in c.get("itens", [])]
                cats = {str(i.get("categoria")) for i in its if isinstance(i, dict) and i.get("categoria")}
                if len(cats) >= 2:
                    ach.append(("aviso", tid, f"mais de uma categoria ({', '.join(sorted(cats)[:3])}) sem filtro: incluir bloco `abas` antes"))
        if not t.get("explicacao"):
            ach.append(("aviso", tid, "sem `explicacao`: a camada Como funciona sai inferida (objetivo, regras, dados, permissões e o que não pode)"))
        # variedade nas listas/tabelas
        for b in t.get("blocos", []):
            itens = b.get("itens", [])
            if b.get("tipo") in ("lista", "tabela") and b.get("tipo") == "lista" and len(itens) >= 4:
                st = {str(i.get("status", "")).lower() for i in itens}
                if len(st) == 1 and "" not in st:
                    ach.append(("aviso", tid, "lista de 4+ itens com um único status: variar (pago, pendente, atrasado)"))
            if b.get("tipo") in ("lista", "grade", "cartoes", "kpis") and len(itens) >= 3:
                for campo in ("valor", "detalhe"):
                    vs = [str(i.get(campo, "")) for i in itens if i.get(campo)]
                    if len(vs) >= 3 and len(set(vs)) == 1:
                        ach.append(("aviso", tid, f"{campo} idêntico em todos os itens ('{vs[0][:25]}'): dados reais variam"))
            if b.get("tipo") == "tabela":
                linhas = b.get("linhas", [])
                if len(linhas) >= 4:
                    for ci in range(len(b.get("colunas", []))):
                        col = [str(l[ci]) for l in linhas if ci < len(l)]
                        if len(col) >= 4 and len(set(col)) == 1:
                            ach.append(("aviso", tid, f"coluna '{b['colunas'][ci]}' com valor idêntico em todas as linhas"))
    # preço redondo demais (em todo o conjunto)
    precos = [m for s in todos for m in re.findall(r"R\$\s?[\d.]+,\d{2}", s)]
    if len(precos) >= 5:
        redondos = [p for p in precos if re.search(r"[\d.]+0,00$|,00$", p) and re.search(r"(?:^|\D)\d*0,00$", p.replace(".", ""))]
        if len(redondos) / len(precos) >= .6:
            ach.append(("aviso", "geral", f"{len(redondos)} de {len(precos)} preços são redondos: usar valores quebrados (R$ 38,50, R$ 127,90)"))
    pcts = [s for s in todos if re.fullmatch(r"\d+%", s.strip())]
    if len(pcts) >= 3 and sum(int(p.strip("% ")) % 5 == 0 for p in pcts) == len(pcts):
        ach.append(("aviso", "geral", "todos os percentuais são múltiplos de 5: dados reais não são"))
    chave = next((w for w in re.split(r"[\s&·—\-]+", nome_negocio.lower()) if len(w) > 3), "")
    if chave and telas and not any(chave in s.lower() for s in todos):
        ach.append(("aviso", "geral", f"nenhuma tela cita o negócio ('{nome_negocio}'): usar o nome e o vocabulário do cliente"))
    # imagens
    com_foto = any(b.get("imagem") for t in telas for b in t.get("blocos", []) for b in [b] + list(b.get("itens", []) if isinstance(b.get("itens"), list) else []) if isinstance(b, dict))
    tem_catalogo = any(b.get("tipo") in ("grade", "galeria", "imagem") for t in telas for b in t.get("blocos", []))
    if tem_catalogo and not com_foto:
        ach.append(("aviso", "geral", "catálogo sem `imagem` declarada: o sistema usa ilustração por contexto; declare `imagem.tema` (e `busca`) em cada item"))
    return ach


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    d = json.load(open(sys.argv[1], encoding="utf8"))
    nome = (d.get("projeto") or d.get("cliente") or "") if isinstance(d, dict) else ""
    ach = auditar(_telas(d), nome if isinstance(nome, str) else "")
    for g, t, m in ach:
        print(f"[{g}] {t}: {m}")
    if not ach:
        print("Conteúdo sem sinais de slop.")
    return 1 if any(g == "bloqueia" for g, _, _ in ach) else 0


if __name__ == "__main__":
    sys.exit(main())
