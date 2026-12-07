"""Camada "Como funciona" dos protótipos: notas por tela, bloco e elemento.

A skill escreve as notas (`telas[].explicacao`, `blocos[].nota`, `itens[].nota`, `acoes[].nota`). Onde faltar, este módulo gera uma
nota mínima a partir da estrutura (para onde leva, quem vê) e marca como "Inferido": a nota automática nunca afirma regra de negócio.

Campos de `nota` (bloco, item ou ação): titulo, clique, origem, regras (texto ou lista), permissao, nao_pode (texto ou lista).
Campos de `explicacao` (tela): objetivo, regras, dados, permissoes, nao_pode, quem.
"""
import re

AUTO_TITULO = {
    "heroi": "Destaque da tela", "atalhos": "Atalhos", "lista": "Lista", "grade": "Catálogo", "tabela": "Tabela", "kanban": "Quadro",
    "cartoes": "Indicadores", "kpis": "Indicadores", "grafico": "Gráfico", "timeline": "Linha do tempo", "formulario": "Formulário",
    "perfil": "Dados do perfil", "opcoes": "Preferências", "sucesso": "Confirmação", "resultado": "Resumo", "imagem": "Imagem", "texto": "Aviso", "abas": "Filtro por abas",
    "galeria": "Galeria", "vazio": "Estado vazio",
}
NAO_ANOTA = {"secao", "sheet"}


def _lista(v):
    if not v:
        return []
    return [str(x) for x in v] if isinstance(v, (list, tuple)) else [str(v)]


def destinos(b):
    ids = []
    for chave in ("destino", "destino_linha"):
        if b.get(chave):
            ids.append(b[chave])
    for chave in ("itens", "acoes"):
        for x in b.get(chave, []) if isinstance(b.get(chave), list) else []:
            if isinstance(x, dict):
                if x.get("destino"):
                    ids.append(x["destino"])
                if x.get("sheet"):
                    ids.append("sheet:" + x["sheet"])
    out = []
    for i in ids:
        if i not in out:
            out.append(i)
    return out


def _nomes(ids, titulos):
    return [titulos.get(i, i) if not i.startswith("sheet:") else "janela de confirmação" for i in ids]


def auto_bloco(b, ctx):
    t = b.get("tipo")
    if t in NAO_ANOTA:
        return None
    nomes = _nomes(destinos(b), ctx["titulos"])
    if t in ("grafico", "timeline", "kpis", "cartoes", "resultado") and not nomes:
        clique = "Somente leitura: não leva a outra tela."
    elif nomes:
        clique = "Leva a: " + ", ".join(dict.fromkeys(nomes)) + "."
    else:
        clique = "Não leva a outra tela."
    titulo = AUTO_TITULO.get(t, t or "Bloco")
    if b.get("titulo") and t in ("grafico", "timeline", "resultado", "lista", "tabela", "sucesso"):
        titulo = str(b["titulo"])
    n = {"titulo": titulo, "clique": clique, "origem": "A confirmar (dado fictício neste protótipo).",
         "permissao": "Visível para: " + ", ".join(ctx["perfis"]) + "."}
    if t == "formulario":
        n["nao_pode"] = "Nada é gravado de verdade no protótipo."
    return n


def auto_acao(a, ctx):
    if a.get("sheet"):
        clique = "Abre a janela de confirmação."
    elif a.get("destino"):
        clique = "Leva a: " + ctx["titulos"].get(a["destino"], a["destino"]) + "."
    elif a.get("mensagem"):
        clique = f"Mostra o aviso \"{a['mensagem']}\"."
    else:
        clique = "Sem ação definida no protótipo."
    return {"titulo": str(a.get("rotulo", "Botão")), "clique": clique, "permissao": "Visível para: " + ", ".join(ctx["perfis"]) + "."}


def geral(t, ctx):
    ex = t.get("explicacao") or {}
    auto = not ex
    plat = "celular" if t.get("plataforma") == "app" else "painel web"
    saidas = []
    for b in t.get("blocos", []):
        for i in _nomes(destinos(b), ctx["titulos"]):
            if i not in saidas:
                saidas.append(i)
    regras = _lista(ex.get("regras"))
    if t.get("passo") and t.get("de"):
        regras.append(f"Etapa {t['passo']} de {t['de']} do fluxo.")
    return {
        "titulo": t.get("titulo", ""),
        "objetivo": ex.get("objetivo") or t.get("subtitulo") or "Objetivo da tela a confirmar.",
        "quem": ex.get("quem") or f"{', '.join(ctx['perfis'])} · {plat}",
        "regras": regras,
        "dados": _lista(ex.get("dados")) or ["Dados fictícios neste protótipo; origem real a confirmar."],
        "permissoes": _lista(ex.get("permissoes")) or [f"Acesso: {', '.join(ctx['perfis'])}. Detalhe de permissão a confirmar."],
        "nao_pode": _lista(ex.get("nao_pode")),
        "saidas": saidas,
        "auto": auto,
    }


def normalizar(nota, auto):
    n = dict(auto or {})
    for k, v in (nota or {}).items():
        if v:
            n[k] = v
    for k in ("regras", "nao_pode"):
        if k in n:
            n[k] = _lista(n[k])
    n["auto"] = not nota
    return n


def injetar(html, gid):
    return re.sub(r"^<(\w+)", lambda m: f'<{m.group(1)} data-g="{gid}"', html, count=1)
