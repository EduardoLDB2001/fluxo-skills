"""Gera o protótipo navegável de alta fidelidade (HTML único) a partir do dimensionamento. Versão 2 (design system de app: painel web e app mobile).

Uso:
    python gerar_prototipo.py entrada.json [--saida PASTA] [--branding branding.json]

O protótipo se comporta como o sistema: tela de login por perfil, início com atalhos, menu por perfil, telas
clicáveis (formulários, tabelas, cartões, resultados simulados, avisos de sucesso) e navegação entre elas.
Cobre todas as funcionalidades do escopo: se houver `prototipo_briefing.telas`, só elas entram (a skill tem de cobrir todas as
funcionalidades); sem elas, um rascunho automático feito de `fluxo` (uma tela por etapa), `dimensionamento.inventario` e `roadmap` prioritário.

`prototipo_briefing.telas` (preferido; a skill preenche com dados realistas, um por funcionalidade):
  [{"id", "titulo", "perfis": ["Tutor"], "plataforma": "app|painel", "menu": true,
    "blocos": [
      {"tipo": "cartoes", "itens": [{"titulo", "valor", "detalhe", "destino"}]},
      {"tipo": "tabela", "colunas": [...], "linhas": [[...]], "destino_linha": "id-da-tela"},
      {"tipo": "formulario", "campos": [{"rotulo", "tipo": "texto|numero|data|hora|select|textarea|checkbox",
                                          "opcoes": [...], "valor": ""}],
       "acoes": [{"rotulo", "destino", "primaria": true, "mensagem": "Salvo"}]},
      {"tipo": "resultado", "titulo", "linhas": [["rótulo", "valor"]]},
      {"tipo": "lista", "itens": [{"titulo", "detalhe", "status", "valor", "destino"}]},
      {"tipo": "kanban", "colunas": [{"titulo", "itens": [{"titulo", "detalhe", "status"}]}]},
      {"tipo": "texto", "texto": "..."}],
    "passo": 2, "de": 4 (opcional: indicador de etapas), "icone": "home|lista|sacola|usuario|grafico|cartao|sino|grade|loja|agenda|ajustes|entrega" (opcional)}]
`plataforma: "app"` vira tela de celular (barra do app, abas embaixo, listas e botão fixo); sem ela, painel web (menu lateral, KPIs, tabelas com status).
`prototipo_briefing.branding` = {"nome", "cor_primaria", "cor_secundaria" (#RRGGBB), "fonte"}; vem de
`extrair_branding.py`. Sem branding: paleta neutra e aviso.
É rascunho de validação com o cliente: dados fictícios e nenhuma regra de negócio real executa.
"""

import argparse
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calcular_faixa import ler_entrada  # noqa: E402

E = html.escape
COR = re.compile(r"^#[0-9a-fA-F]{6}$")


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"[áàâã]", "a", re.sub(r"[éê]", "e", re.sub(r"í", "i", re.sub(r"[óôõ]", "o", re.sub(r"ú", "u", re.sub(r"ç", "c", str(s).lower()))))))).strip("-") or "tela"


def perfis_do(d):
    tab = d.get("perfis", {}).get("tabela", [])
    nomes = [str(l[0]) for l in tab if l]
    if nomes:
        return nomes
    achados = []
    for l in d.get("dimensionamento", {}).get("inventario", []):
        for p in re.split(r",| e ", str(l[1]) if len(l) > 1 else ""):
            p = p.strip()
            if p and p not in achados:
                achados.append(p)
    return achados or ["Usuário"]


def campos_de(dados):
    """'Entra: pet, serviço, horário. Sai: ...' -> campos de formulário."""
    m = re.search(r"Entra:\s*([^.]*)", str(dados))
    if not m:
        return []
    out = []
    for x in re.split(r",| e ", m.group(1)):
        x = x.strip(" .")
        if not x:
            continue
        r = x.lower()
        tipo = "numero" if re.search(r"peso|quantidade|valor|idade|número|qtd", r) else \
               "data" if re.search(r"\bdata\b|dose|vencimento|prazo", r) else \
               "hora" if re.search(r"horário|hora", r) else \
               "select" if re.search(r"tipo|serviço|categoria|status|escolh|cl[ií]nica|perfil", r) else "texto"
        out.append({"rotulo": x[:1].upper() + x[1:], "tipo": tipo, "opcoes": ["Selecione", "Opção 1", "Opção 2", "Opção 3"] if tipo == "select" else []})
    return out


def sai_de(dados):
    m = re.search(r"Sai:\s*([^.]*)", str(dados))
    return [[x.strip(" ."), "exemplo"] for x in re.split(r",| e ", m.group(1)) if x.strip(" .")] if m else []


def telas_automaticas(d, perfis, existentes):
    """Rascunho: uma tela por etapa do fluxo, por jornada do inventário e por item prioritário do roadmap."""
    telas, usados = [], {t["id"] for t in existentes}
    titulos = " ".join(_norm(t["titulo"]) for t in existentes)

    def novo(tid):
        base, n = tid, 2
        while tid in usados:
            tid, n = f"{base}-{n}", n + 1
        usados.add(tid)
        return tid

    for e in d.get("fluxo", []):
        quem = str(e.get("quem", ""))
        dono = [p for p in perfis if p.lower() in quem.lower()] or perfis[:1]
        titulo = str(e.get("etapa", "")).rstrip(".")
        if _norm(titulo) in titulos:
            continue
        blocos = []
        campos = campos_de(e.get("dados", ""))
        res = sai_de(e.get("dados", ""))
        if campos:
            blocos.append({"tipo": "formulario", "campos": campos, "acoes": [{"rotulo": "Confirmar", "primaria": True, "mensagem": "Salvo (simulado)", "mostrar": "res"}]})
        else:
            blocos.append({"tipo": "texto", "texto": titulo})
            blocos.append({"tipo": "formulario", "campos": [], "acoes": [{"rotulo": "Concluir", "primaria": True, "mensagem": "Etapa concluída (simulado)", "mostrar": "res"}]})
        blocos.append({"tipo": "resultado", "titulo": "Resultado", "linhas": res or [["Situação", "Concluído"]], "oculto": True, "id": "res"})
        if e.get("validacoes"):
            blocos.insert(0, {"tipo": "texto", "texto": "Regra: " + str(e["validacoes"])})
        plataforma = "app" if "(app)" in quem.lower() else "painel"
        telas.append({"id": novo(slug(titulo)[:40]), "titulo": titulo, "perfis": dono, "plataforma": plataforma, "menu": True, "blocos": blocos})
        titulos += " " + _norm(titulo)
    cobertos = " ".join(_norm(t["titulo"]) for t in existentes + telas)
    for l in d.get("dimensionamento", {}).get("inventario", []):
        jor = str(l[0])
        quem = str(l[1]) if len(l) > 1 else ""
        if _norm(jor) in cobertos:
            continue
        dono = [p for p in perfis if p.lower() in quem.lower()] or (perfis if "todos" in quem.lower() else perfis[:1])
        regra = str(l[3]) if len(l) > 3 else ""
        telas.append({"id": novo(slug(jor)[:40]), "titulo": jor, "perfis": dono, "plataforma": "app" if "app" in str(l[2] if len(l) > 2 else "").lower() else "painel", "menu": True,
                      "blocos": ([{"tipo": "texto", "texto": "Regra: " + regra}] if regra else []) +
                                [{"tipo": "formulario", "campos": [], "acoes": [{"rotulo": "Concluir", "primaria": True, "mensagem": "Concluído (simulado)"}]}]})
        cobertos += " " + _norm(jor)
    for l in d.get("roadmap", []):
        if len(l) > 2 and str(l[2]).lower() == "prioritário":
            nome = str(l[1])
            if _mesma(nome, cobertos):
                continue
            telas.append({"id": novo(slug(nome)[:40]), "titulo": nome, "perfis": perfis, "plataforma": "painel", "menu": True,
                          "blocos": [{"tipo": "texto", "texto": "Funcionalidade do escopo; detalhar a tela com o cliente."},
                                     {"tipo": "formulario", "campos": [], "acoes": [{"rotulo": "Concluir", "primaria": True, "mensagem": "Concluído (simulado)"}]}]})
            cobertos += " " + _norm(nome)
    return telas


def _norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^\w ]", "", str(s).lower())).strip()


def _mesma(nome, texto):
    palavras = {w[:5] for w in re.findall(r"\w{4,}", _norm(nome))}
    alvo = {w[:5] for w in re.findall(r"\w{4,}", _norm(texto))}
    return len(palavras) > 0 and len(palavras & alvo) >= min(2, len(palavras))


# ---------------------------------------------------------------- visual: sub skill design-system
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "design-system"))
import ds_render  # noqa: E402
import ds_imagem  # noqa: E402
import auditar_conteudo  # noqa: E402


def montar(d, brand):
    projeto = d.get("projeto", "Projeto")
    perfis = perfis_do(d)
    briefing = d.get("prototipo_briefing", {})
    explicitas = [t for t in briefing.get("telas", []) if t.get("titulo")]
    for t in explicitas:
        t.setdefault("id", slug(t["titulo"]))
        t.setdefault("perfis", perfis)
    telas = explicitas if (explicitas and briefing.get("somente_telas", True)) else explicitas + telas_automaticas(d, perfis, explicitas)
    sem_marca = not COR.match(str(brand.get("cor_primaria", "")))
    for gravidade, tela, msg in auditar_conteudo.auditar(telas, projeto):
        print(f"ANTI-SLOP [{gravidade}] {tela}: {msg}", file=sys.stderr)
    return ds_render.montar(projeto, str(brand.get("nome") or projeto), brand, telas, perfis, sem_marca)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada")
    ap.add_argument("--saida", default=None)
    ap.add_argument("--branding", default=None, help="JSON gerado por extrair_branding.py")
    ap.add_argument("--sem-fotos-online", action="store_true", help="não busca foto na web (padrão: busca por palavra-chave em inglês e cai na ilustração se falhar)")
    ap.add_argument("--fotos-online", action="store_true", help="(já é o padrão)")
    ap.add_argument("--sem-revisor", action="store_true", help="não roda o revisor automático de protótipo")
    ap.add_argument("--pasta-imagens", default=".", help="pasta com as imagens do cliente citadas em imagem.src")
    a = ap.parse_args()
    ds_imagem.FOTOS_ONLINE = not a.sem_fotos_online
    ds_imagem.PASTA_BASE = a.pasta_imagens
    sys.stdout.reconfigure(encoding="utf-8")
    d = ler_entrada(a.entrada)
    brand = dict(d.get("prototipo_briefing", {}).get("branding", {}))
    if a.branding:
        brand.update({k: v for k, v in json.load(open(a.branding, encoding="utf8")).items() if v})
    if not (d.get("dimensionamento", {}).get("inventario") or d.get("fluxo") or d.get("prototipo_briefing", {}).get("telas")):
        sys.exit("Erro: sem jornadas (dimensionamento.inventario), fluxo ou telas. Nada para prototipar.")
    pasta = a.saida or os.path.dirname(os.path.abspath(a.entrada))
    os.makedirs(pasta, exist_ok=True)
    nome = re.sub(r'[\\/:*?"<>|]+', "-", d.get("projeto", "Projeto")).strip(" .") or "Projeto"
    destino = os.path.join(pasta, f"[Protótipo] {nome}.html")
    htm = montar(d, brand)
    open(destino, "w", encoding="utf8").write(htm)
    print(f"HTML: {destino} ({htm.count('class=\"tela')} telas, {len(perfis_do(d))} perfis)")
    if not a.sem_revisor:
        import revisar_prototipo
        erros, _, clicou = revisar_prototipo.revisar(destino)
        if erros:
            print("REVISOR: corrigir os erros acima e gerar de novo; não entregar protótipo reprovado.", file=sys.stderr)
            sys.exit(1)
    if not COR.match(str(brand.get("cor_primaria", ""))):
        print("AVISO: sem referência de branding. Pedir o site ou o PDF do cliente e rodar extrair_branding.py.")


if __name__ == "__main__":
    main()
