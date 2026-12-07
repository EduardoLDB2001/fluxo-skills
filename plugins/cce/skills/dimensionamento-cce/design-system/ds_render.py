"""Renderiza telas (JSON de blocos) no design system de CCE. Uso: ds_render.montar(...) chamado por gerar_prototipo.py."""
import copy
import html
import json
import math
import os
import re
import sys
import zlib

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import tokens  # noqa: E402
import ds_imagem  # noqa: E402
import ds_guia  # noqa: E402

E = html.escape
ICONES = {
    "home": "M3 11l9-8 9 8M5 10v10h14V10", "lista": "M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01",
    "sacola": "M6 7h12l1 13H5L6 7zM9 7a3 3 0 016 0", "usuario": "M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2M12 11a4 4 0 100-8 4 4 0 000 8",
    "grafico": "M4 20V10M10 20V4M16 20v-7M22 20H2", "cartao": "M2 6h20v12H2zM2 10h20", "sino": "M18 8a6 6 0 10-12 0c0 7-3 9-3 9h18s-3-2-3-9M13.7 21a2 2 0 01-3.4 0",
    "grade": "M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z", "loja": "M3 9l2-5h14l2 5M4 9v11h16V9M9 20v-6h6v6",
    "agenda": "M3 5h18v16H3zM3 10h18M8 3v4M16 3v4", "ajustes": "M4 21v-7M4 10V3M12 21v-9M12 8V3M20 21v-5M20 12V3M1 14h6M9 8h6M17 16h6",
    "entrega": "M1 6h13v10H1zM14 10h5l3 3v3h-8zM6 19a2 2 0 100-4 2 2 0 000 4M18 19a2 2 0 100-4 2 2 0 000 4",
    "ok": "M5 13l4 4L19 7", "seta": "M9 6l6 6-6 6", "voltar": "M15 6l-6 6 6 6", "ponto": "M12 12h.01",
    "busca": "M11 19a8 8 0 100-16 8 8 0 000 16zM21 21l-4.3-4.3", "mais": "M12 5v14M5 12h14", "filtro": "M3 5h18l-7 8v6l-4-2v-4L3 5z",
    "baixar": "M12 3v12M7 10l5 5 5-5M4 21h16", "relogio": "M12 21a9 9 0 100-18 9 9 0 000 18zM12 7v5l3 2",
    "pin": "M12 21s7-6.2 7-12a7 7 0 10-14 0c0 5.8 7 12 7 12zM12 11.5a2.5 2.5 0 100-5 2.5 2.5 0 000 5z",
    "telefone": "M5 4h4l2 5-2.5 1.5a11 11 0 005 5L15 13l5 2v4a2 2 0 01-2 2A16 16 0 013 6a2 2 0 012-2z",
    "estrela": "M12 3l2.8 5.7 6.2.9-4.5 4.4 1 6.2L12 17.3 6.5 20.2l1-6.2L3 9.6l6.2-.9L12 3z",
    "coracao": "M12 21s-8-5-8-11a4.5 4.5 0 018-2.8A4.5 4.5 0 0120 10c0 6-8 11-8 11z", "lixeira": "M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3",
    "editar": "M4 20h4L19 9l-4-4L4 16v4zM13.5 6.5l4 4", "mais_h": "M5 12h.01M12 12h.01M19 12h.01",
    "sol": "M12 16a4 4 0 100-8 4 4 0 000 8zM12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4",
    "tendencia_baixo": "M3 7l6 6 4-4 8 8M15 17h6v-6", "lua": "M21 12.8A9 9 0 1111.2 3a7 7 0 009.8 9.8z", "tendencia": "M3 17l6-6 4 4 8-8M15 7h6v6",
    "carteira": "M3 7a2 2 0 012-2h13v4M3 7v11a2 2 0 002 2h15V9H5a2 2 0 01-2-2zM16 14h.01", "pacote": "M21 8l-9-5-9 5v8l9 5 9-5V8zM3 8l9 5 9-5M12 13v8",
    "grupo": "M17 21v-2a4 4 0 00-4-4H7a4 4 0 00-4 4v2M10 11a4 4 0 100-8 4 4 0 000 8M21 21v-2a4 4 0 00-3-3.9M16 3.1a4 4 0 010 7.8",
    "escudo": "M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6l8-3z", "raio": "M13 2L4 14h7l-1 8 9-12h-7l1-8z", "fechar": "M6 6l12 12M18 6L6 18",
    "baixo": "M6 9l6 6 6-6", "enviar": "M22 2L11 13M22 2l-7 20-4-9-9-4 20-7z", "qr": "M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h3v3h-3zM20 14v.01M14 20h3M20 17v4",
    "chat": "M21 12a8 8 0 01-11.6 7.1L3 21l1.9-5.4A8 8 0 1121 12z", "copiar": "M9 9h11v11H9zM5 15V4h11",
    "link": "M10 14a4 4 0 005.7 0l3-3a4 4 0 00-5.7-5.7l-1 1M14 10a4 4 0 00-5.7 0l-3 3a4 4 0 005.7 5.7l1-1",
    "imagem": "M3 5h18v14H3zM3 16l5-5 4 4 3-3 6 6M9 9.5h.01", "sinal": "M2 20h.01M7 20v-4M12 20v-8M17 20V8M22 20V4",
    "ajuda": "M12 21a9 9 0 100-18 9 9 0 000 18zM9.1 9.2a3 3 0 015.8 1c0 2-3 2.4-3 4.3M12 17.6h.01", "wifi": "M5 12.5a10 10 0 0114 0M8.5 16a5 5 0 017 0M12 20h.01", "bateria": "M2 8h16v8H2zM22 11v2",
}
ICONE_POR_PALAVRA = [
    (("início", "inicio", "home", "resumo"), "home"), (("pedido", "compra", "venda", "ordem", "fila", "encomenda", "lista"), "lista"),
    (("carrinho", "sacola", "cesta", "checkout"), "sacola"), (("cardápio", "cardapio", "produto", "catálogo", "catalogo", "estoque", "item", "loja"), "grade"),
    (("perfil", "conta", "usuário", "usuario", "pessoa"), "usuario"), (("cliente", "equipe", "time", "grupo"), "grupo"),
    (("relatório", "relatorio", "dashboard", "indicador", "resultado", "financeiro", "métrica", "metrica"), "grafico"),
    (("pagamento", "pix", "cobrança", "cobranca", "caixa", "fatura"), "cartao"), (("aviso", "notific", "alerta"), "sino"),
    (("unidade", "filial"), "loja"), (("agenda", "horário", "horario", "agend", "reserva", "calend"), "agenda"),
    (("orçament", "orcament"), "lista"), (("pagar", "pagto"), "cartao"), (("histór", "histor", "registro", "alteraç", "alterac"), "relogio"),
    (("desconto", "aprovaç", "aprovac"), "escudo"), (("limite", "diagnóst", "diagnost"), "ajustes"), (("preço", "preco", "peças", "pecas"), "carteira"), (("andamento",), "raio"),
    (("config", "ajuste", "preferên", "preferen"), "ajustes"), (("entrega", "retirada", "rota", "delivery", "acompanh"), "entrega"),
]
VERDE = ("pago", "confirmad", "entregue", "conclu", "ativo", "aprovad", "pronto", "recebid", "finaliz", "retirad", "disponível", "disponivel", "ok")
AMBAR = ("pendente", "aguard", "preparo", "análise", "analise", "agendad", "andamento", "rascunho", "a caminho", "novo")
VERM = ("cancel", "atras", "recus", "falh", "negad", "vencid", "esgotad", "indisponível", "indisponivel")


def icone(titulo="", nome=None, cls="ic"):
    if not nome or nome not in ICONES:
        t = str(titulo).lower()
        nome = next((n for pals, n in ICONE_POR_PALAVRA if any(p in t for p in pals)), nome if nome in ICONES else "ponto")
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" '
            f'stroke-linecap="round" stroke-linejoin="round"><path d="{ICONES[nome]}"/></svg>')


def chip(txt):
    t = str(txt).strip().lower()
    if not t or len(t) > 28 or re.search(r"\d{2}[:/]\d{2}|r\$", t):
        return None
    if any(p in t for p in VERM):
        return "erro"
    if any(p in t for p in VERDE):
        return "ok"
    if any(p in t for p in AMBAR):
        return "aviso"
    return None


def chip_html(txt):
    c = chip(txt)
    return f'<span class="chip {c}">{E(str(txt))}</span>' if c else E(str(txt))


def _h(txt):
    return sum(ord(c) * (i + 3) for i, c in enumerate(str(txt))) % 360


def _num_var(txt, f):
    """Escala o primeiro número de um texto ("R$ 12.400", "86%", "14") para variar com o filtro (dado fictício)."""
    m = re.search(r"\d[\d.]*(?:,\d+)?", str(txt))
    if not m:
        return txt
    bruto = m.group(0)
    v = float(bruto.replace(".", "").replace(",", "."))
    n = v * f
    if "%" in str(txt):
        n = min(n, 99.0)
    dec = len(bruto.split(",")[1]) if "," in bruto else 0
    novo = f"{n:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return str(txt)[:m.start()] + novo + str(txt)[m.end():]


def _fator(rot, chave):
    return .55 + (zlib.crc32(f"{rot}|{chave}".encode()) % 70) / 100


def _variantes(b, render, ativo=""):
    """Todo gráfico e KPI reage ao filtro da tela: um bloco por rótulo (b['por_filtro'] manda; sem ele, variação fictícia estável)."""
    if b.get("aba"):
        return None  # bloco já é específico de uma aba
    rots = list(b.get("por_filtro") or {}) or list(CTX.get("filtros_tela", []))
    if len(rots) < 2:
        return None
    por = b.get("por_filtro") or {}
    show = rots.index(ativo) if ativo in rots else 0
    out = ""
    for k, r in enumerate(rots):
        bb = copy.deepcopy(b)
        if r in por:
            bb.update(por[r])
        elif k > 0:
            f = _fator(r, b.get("titulo", ""))
            if bb.get("serie"):
                bb["serie"] = [round(v * f * (.88 + (zlib.crc32(f"{r}{i}".encode()) % 24) / 100), 1) for i, v in enumerate(bb["serie"])]
            for c in bb.get("itens", []):
                if c.get("valor"):
                    c["valor"] = _num_var(c["valor"], f)
                if c.get("serie"):
                    c["serie"] = [round(v * f, 1) for v in c["serie"]]
        out += f'<div data-v="{E(str(r))}"{"" if k == show else " hidden"}>{render(bb, k)}</div>'
    return f'<div data-var>{out}</div>'


def _grade_kpis(b, app):
    cs = ""
    for c in b.get("itens", []):
        dl = str(c.get("delta", ""))
        neg = dl.strip().startswith("-") or dl.strip().startswith("−")
        bom = c.get("bom", not neg)
        cs += (f'<div class="kpi" {_go(c.get("destino"))}><div class="rot"><span>{E(str(c.get("titulo", "")))}</span>'
               + (f'<span class="delta {"" if bom else "neg"}">{icone("", "tendencia_baixo" if neg else "tendencia")}{E(dl)}</span>' if dl else "") +
               f'</div><div class="num">{E(str(c.get("valor", "")))}</div>' + (spark(c.get("serie")) if not app else "") +
               f'<div class="rod"><span>{E(str(c.get("detalhe", "")))}</span></div></div>')
    return f'<div class="kpis">{cs}</div>'


SINO = {}


def _go(d):
    return f'data-go="{E(str(d))}"' if d else ""


def _ini(txt):
    p = re.findall(r"\w", str(txt))
    return (p[0] if p else "·").upper()


def _iniciais(nome):
    ps = [x for x in re.split(r"\s+", str(nome).strip()) if x]
    return ("".join(x[0] for x in ps[:2]) or "?").upper()


class Marca:
    """Variações derivadas da marca (usadas em capas e avatares sem cor fixa)."""
    def __init__(self, brand):
        c = brand.get("cor_primaria") if tokens.COR.match(str(brand.get("cor_primaria", ""))) else tokens.PADRAO
        self.h, self.s, self.l = tokens.hsl(c)

    def capa(self, chave):
        d = (_h(chave) % 7 - 3) * 14
        s = min(.75, max(.35, self.s))
        return (f"linear-gradient(135deg,{tokens._hsl(self.h + d, s, .46)},{tokens._hsl(self.h + d + 28, s, .30)})")

    def avatar(self, chave):
        d = (_h(chave) % 9 - 4) * 16
        return tokens._hsl(self.h + d, min(.6, max(.3, self.s)), .42)


M = None


def avatar(nome):
    return f'<div class="avatar" style="background:{M.avatar(nome)}">{E(_iniciais(nome))}</div>'


def spark(serie, w=200, h=38):
    if not serie or len(serie) < 2:
        return ""
    lo, hi = min(serie), max(serie)
    rng = (hi - lo) or 1
    pts = [(i * w / (len(serie) - 1), h - 4 - (v - lo) / rng * (h - 8)) for i, v in enumerate(serie)]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = d + f" L{w},{h} L0,{h} Z"
    gid = "g" + str(abs(hash(tuple(serie))) % 99999)
    return (f'<svg class="spark" viewBox="0 0 {w} {h}" preserveAspectRatio="none"><defs><linearGradient id="{gid}" x1="0" x2="0" y1="0" y2="1">'
            f'<stop offset="0" stop-color="var(--b500)" stop-opacity=".28"/><stop offset="1" stop-color="var(--b500)" stop-opacity="0"/></linearGradient></defs>'
            f'<path d="{area}" fill="url(#{gid})"/><path d="{d}" fill="none" stroke="var(--b500)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def grafico_svg(b, app=False, gid="gl1"):
    serie, rot = b.get("serie", []), b.get("rotulos", [])
    if not serie:
        return ""
    W, H, P = (340, 170, 22) if app else (900, 210, 26)
    hi = max(serie) or 1
    n = len(serie)
    gl = "".join(f'<line class="gl" x1="0" x2="{W}" y1="{P + (H - 2 * P) * k / 3:.0f}" y2="{P + (H - 2 * P) * k / 3:.0f}" stroke-dasharray="3 4"/>' for k in range(4))
    if b.get("tipo_grafico", "barras") == "linha":
        pts = [(P + i * (W - 2 * P) / max(n - 1, 1), H - P - v / hi * (H - 2 * P)) for i, v in enumerate(serie)]
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        corpo = (f'<defs><linearGradient id="{gid}" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="var(--b500)" stop-opacity=".3"/><stop offset="1" stop-color="var(--b500)" stop-opacity="0"/></linearGradient></defs>'
                 f'<path d="{d} L{pts[-1][0]:.1f},{H - P} L{pts[0][0]:.1f},{H - P} Z" fill="url(#{gid})"/><path d="{d}" fill="none" stroke="var(--b500)" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>'
                 f'<circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="4.5" fill="var(--surf)" stroke="var(--b500)" stroke-width="2.5"/>')
    else:
        bw = (W - 2 * P) / n
        dest = b.get("destaque", n - 1)
        corpo = "".join(f'<rect x="{P + i * bw + bw * .18:.1f}" y="{H - P - v / hi * (H - 2 * P):.1f}" width="{bw * .64:.1f}" height="{v / hi * (H - 2 * P):.1f}" rx="5" '
                        f'fill="{"var(--acento)" if i == dest else "var(--b200)"}" opacity="{1 if i == dest else .85}"/>' for i, v in enumerate(serie))
    eixo = "".join(f'<text class="eixo" font-size="{12 if app else 11}" x="{P + (i + .5) * (W - 2 * P) / n if b.get("tipo_grafico", "barras") != "linha" else P + i * (W - 2 * P) / max(n - 1, 1):.1f}" y="{H - 4}" text-anchor="middle">{E(str(r))}</text>' for i, r in enumerate(rot))
    return f'<svg viewBox="0 0 {W} {H}">{gl}{corpo}{eixo}</svg>'


def linha_lista(titulo, detalhe="", direita="", destino=None, lead=None, g=""):
    if lead is None:
        lead = tile("lista", "") if str(titulo).lstrip().startswith("#") else avatar(titulo)
    return (f'<div class="item" {_go(destino)}{g}>{lead}'
            f'<div class="meio"><b>{E(str(titulo))}</b><small>{E(str(detalhe))}</small></div><div class="dir">{direita}</div>'
            + (icone("", "seta", "ic seta") if destino else "") + '</div>')


def tile(nome, titulo=""):
    return f'<div class="tile">{icone(titulo, nome)}</div>'


CTX = {"titulos": {}, "perfis": [], "tid": "", "lista": [], "todas": {}}


def _reg(nota, auto):
    CTX["lista"].append(ds_guia.normalizar(nota, auto))
    return f'{CTX["tid"]}-{len(CTX["lista"])}'


def _nt(c):
    """Nota explícita de um item (lista, grade, atalho, post). Sem nota, não anota."""
    return f' data-g="{_reg(c["nota"], None)}"' if isinstance(c, dict) and c.get("nota") else ""


def _na(a):
    """Botão: nota explícita ou automática (para onde leva)."""
    return f' data-g="{_reg(a.get("nota"), ds_guia.auto_acao(a, CTX))}"'


def bloco_g(b, app):
    h = bloco_html(b, app)
    if b.get("aba") and h.startswith("<"):
        ativa = CTX.get("aba_ativa", "")
        lista = b["aba"] if isinstance(b["aba"], list) else [b["aba"]]
        h = re.sub(r"^<(\w+)", lambda m: f'<{m.group(1)} data-aba="{E("|".join(map(str, lista)))}"' + ("" if ativa in map(str, lista) or not ativa else " hidden"), h, count=1)
    if b.get("tipo") in ds_guia.NAO_ANOTA or not h.startswith("<"):
        return h
    auto = ds_guia.auto_bloco(b, CTX)
    if auto is None:
        return h
    return ds_guia.injetar(h, _reg(b.get("nota"), auto))


def bloco_html(b, app):
    t = b.get("tipo")
    if t == "texto":
        return f'<div class="nota">{icone("", "sino")}<span>{E(str(b.get("texto", "")))}</span></div>'
    if t == "imagem":
        leg = f'<figcaption><b>{E(str(b.get("titulo", "")))}</b><small>{E(str(b.get("detalhe", "")))}</small></figcaption>' if b.get("titulo") else ""
        return f'<figure class="banner" {_go(b.get("destino"))}>{ds_imagem.foto(b.get("imagem") or b.get("titulo", ""), b.get("titulo", ""), "foto")}{leg}</figure>'
    if t == "galeria":
        return '<div class="galeria">' + "".join(ds_imagem.foto(x if isinstance(x, (dict, str)) else None, "", "foto") for x in b.get("itens", [])) + "</div>"
    if t == "heroi":
        ac = "".join(f'<button {_go(a.get("destino"))}{_na(a)} data-msg="{E(str(a.get("mensagem", "")))}">{icone(a.get("rotulo", ""), a.get("icone"))}{E(str(a.get("rotulo", "")))}</button>' for a in b.get("acoes", []))
        fundo = f'<div class="fundo-h">{ds_imagem.foto(b["imagem"], b.get("titulo", ""), "foto")}</div>' if ds_imagem.real(b.get("imagem")) else ""
        return (f'<div class="heroi{" com-foto" if fundo else ""}">{fundo}<small>{E(str(b.get("titulo", "")))}</small><div class="valor">{E(str(b.get("valor", "")))}</div>'
                f'<div class="det">{E(str(b.get("detalhe", "")))}</div>' + (f'<div class="acoes-h">{ac}</div>' if ac else "") + '</div>')
    if t == "atalhos":
        return '<div class="atalhos">' + "".join(f'<div class="atalho" {_go(a.get("destino"))}{_nt(a)}><div class="tile">{icone(a.get("rotulo", ""), a.get("icone"))}</div>{E(str(a.get("rotulo", "")))}</div>' for a in b.get("itens", [])) + "</div>"
    if t == "secao":
        return f'<div class="sec-rot">{E(str(b.get("texto", "")))}</div>'
    if t in ("cartoes", "kpis"):
        itens = b.get("itens", [])
        if app and not all(c.get("valor") for c in itens):
            return '<div class="lista">' + "".join(linha_lista(c.get("titulo", ""), c.get("detalhe", ""), "", c.get("destino"), tile(c.get("icone"), c.get("titulo", ""))) for c in itens) + "</div>"
        def grade_kpis(bb, _k=0):
            return _grade_kpis(bb, app)
        v = _variantes(b, grade_kpis, CTX.get("aba_ativa", ""))
        return v if v else _grade_kpis(b, app)
    if t == "grafico":
        render = lambda bb, k: grafico_svg(bb, app, f"gl{k}{abs(hash(str(b.get('titulo', '')))) % 999}")
        v = _variantes(b, render, CTX.get("aba_ativa", ""))
        corpo_g = v if v else grafico_svg(b, app)
        return (f'<div class="cartao graf"><h4>{E(str(b.get("titulo", "")))}</h4><div class="sub2">{E(str(b.get("detalhe", "")))}</div>{corpo_g}</div>')
    if t == "abas":
        itens = b.get("itens", [])
        return '<div class="seg" style="margin-bottom:14px">' + "".join(f'<button data-f="{"*" if k == 0 else E(str(x))}" class="{"on" if k == b.get("ativo", 0) else ""}">{E(str(x))}</button>' for k, x in enumerate(itens)) + "</div>"
    if t == "lista":
        itens = b.get("itens", [])
        corpo = "".join(
            f'<div data-st="{E(str(c.get("status", "")))} {E(str(c.get("titulo", "")))}">' + linha_lista(
                c.get("titulo", ""), c.get("detalhe", ""),
                (f'<span class="val">{E(str(c["valor"]))}</span>' if c.get("valor") else "") + (chip_html(c["status"]) if c.get("status") else ""),
                c.get("destino"), ds_imagem.foto(c["imagem"], c.get("titulo", ""), "miniatura") if c.get("imagem") else (tile(c["icone"], c.get("titulo", "")) if c.get("icone") else None), _nt(c)) + "</div>" for c in itens)
        busca = ('<div class="barra-ferr"><div class="busca">' + icone("", "busca") + '<input placeholder="Buscar"></div></div>') if b.get("busca") else ""
        return f'<div class="lista filtravel">{busca}{corpo}</div>'
    if t == "tabela":
        cols, linhas, dest = b.get("colunas", []), b.get("linhas", []), b.get("destino_linha")
        status_col = next((i for i, c in enumerate(cols) if str(c).lower() in ("status", "situação", "situacao")), None)
        if app:
            out = []
            for l in linhas:
                l = [str(x) for x in l]
                st = next((x for x in l[1:] if chip(x)), "")
                resto = [x for x in l[1:] if x != st]
                out.append(f'<div data-st="{E(" ".join(l))}">' + linha_lista(l[0] if l else "", " · ".join(resto[:3]), chip_html(st) if st else "", dest) + "</div>")
            return '<div class="lista filtravel">' + "".join(out) + "</div>"
        numre = r"(R\$ ?)?[\d.,]+%?( min| h)?"
        numcol = [bool(linhas) and all(re.fullmatch(numre, str(l[i])) for l in linhas if i < len(l)) for i in range(len(cols))]
        th = "".join(f'<th class="{"num" if numcol[i] else ""}">{E(str(c))}</th>' for i, c in enumerate(cols))
        def cel(v, i):
            s = str(v)
            cls = "id" if re.fullmatch(r"#?\w{0,3}[-]?\d{2,}", s) and s.startswith("#") else ("num" if numcol[i] else "")
            if i == 0 and not cls and len(cols) > 2 and not chip(s):
                return f'<td class="{cls}"><div style="display:flex;align-items:center;gap:10px">{avatar(s)}<b style="font-weight:600">{E(s)}</b></div></td>'
            return f'<td class="{cls}">{chip_html(s)}</td>'
        tr = "".join(f'<tr data-st="{E(" ".join(map(str, l)))}" {_go(dest)}>' + "".join(cel(c, i) for i, c in enumerate(l)) + "</tr>" for l in linhas)
        filtros = b.get("filtros") or sorted({str(l[status_col]) for l in linhas if status_col is not None and status_col < len(l)})
        ferr = ""
        if b.get("busca", True) or filtros:
            seg = ('<div class="seg"><button class="on" data-f="*">Todos</button>' + "".join(f'<button data-f="{E(str(x))}">{E(str(x))}</button>' for x in filtros[:5]) + "</div>") if filtros else ""
            ferr = f'<div class="barra-ferr"><div class="busca">{icone("", "busca")}<input placeholder="Buscar"></div>{seg}<span class="sp"></span><button class="btn peq">{icone("", "baixar")}Exportar</button></div>'
        pag = f'<div class="pag"><span>{len(linhas)} registros</span><span>Página 1 de 1</span></div>'
        return f'<div class="cartao tab filtravel">{ferr}<div class="rolar"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>{pag}</div>'
    if t == "kanban":
        cols = "".join(
            f'<div class="coluna"><h5>{E(str(c.get("titulo", "")))} <i>{len(c.get("itens", []))}</i></h5>'
            + "".join(f'<div class="post" data-st="{E(" ".join(str(x.get(k, "")) for k in ("categoria", "titulo", "detalhe", "status")))}" {_go(x.get("destino"))}{_nt(x)}><b>{E(str(x.get("titulo", "")))}</b><small>{E(str(x.get("detalhe", "")))}</small>' + (chip_html(x["status"]) if x.get("status") else "") + "</div>" for x in c.get("itens", [])) + "</div>"
            for c in b.get("colunas", []))
        return f'<div class="kanban">{cols}</div>'
    if t == "grade":
        cs = ""
        for c in b.get("itens", []):
            cs += (f'<div class="prod" data-st="{E(" ".join(str(c.get(k, "")) for k in ("categoria", "titulo", "detalhe", "etiqueta")))}" {_go(c.get("destino"))}{_nt(c)}><div class="capa">{ds_imagem.foto(c.get("imagem"), c.get("titulo", ""))}'
                   + (f'<span class="chip">{E(str(c["etiqueta"]))}</span>' if c.get("etiqueta") else "") + '</div>'
                   f'<div class="corpo"><b>{E(str(c.get("titulo", "")))}</b><small>{E(str(c.get("detalhe", "")))}</small><div class="linha"><span class="val">{E(str(c.get("valor", "")))}</span>'
                   f'<button class="add" data-msg="Adicionado" aria-label="Adicionar">{icone("", "mais")}</button></div></div></div>')
        return f'<div class="grade">{cs}</div>'
    if t == "timeline":
        cs = ""
        for x in b.get("itens", []):
            est = x.get("estado", "pendente")
            cs += (f'<div class="tl {est}"><div class="bol">{icone("", "ok") if est == "feito" else ""}</div><div style="flex:1"><b>{E(str(x.get("titulo", "")))}</b><small>{E(str(x.get("detalhe", "")))}</small></div>'
                   f'<span class="h">{E(str(x.get("hora", "")))}</span></div>')
        cab = f'<h4>{E(str(b["titulo"]))}</h4><div class="sub2">{E(str(b.get("detalhe", "")))}</div>' if b.get("titulo") else ""
        return f'<div class="cartao">{cab}<div class="timeline">{cs}</div></div>'
    if t == "perfil":
        st = "".join(f'<div><b>{E(str(v))}</b><small>{E(str(k))}</small></div>' for k, v in b.get("stats", []))
        return (f'<div class="cartao"><div class="perfil-c">{avatar(b.get("nome", ""))}<h4 style="margin-top:6px;font-size:18px">{E(str(b.get("nome", "")))}</h4>'
                f'<small style="color:var(--tx3)">{E(str(b.get("detalhe", "")))}</small>' + (f'<div class="stats">{st}</div>' if st else "") + "</div></div>")
    if t == "opcoes":
        return '<div class="lista">' + "".join(
            f'<div class="opcao"><div style="display:flex;gap:12px;align-items:center">{tile(x.get("icone"), x.get("titulo", ""))}<div><b>{E(str(x.get("titulo", "")))}</b><small>{E(str(x.get("detalhe", "")))}</small></div></div>'
            + (f'<button class="switch {"on" if x.get("ligado") else ""}" aria-label="alternar"></button>' if "ligado" in x else icone("", "seta", "ic seta")) + "</div>" for x in b.get("itens", [])) + "</div>"
    if t in ("vazio", "sucesso"):
        ac = b.get("acao") or {}
        btn = (f'<button class="btn prim" style="margin-top:10px" {_go(ac.get("destino"))}{_na(ac)} data-msg="{E(str(ac.get("mensagem", "")))}">{E(str(ac.get("rotulo", "")))}</button>') if ac else ""
        return f'<div class="cartao {t}"><div class="tile">{icone("", "ok" if t == "sucesso" else b.get("icone", "pacote"))}</div><h4>{E(str(b.get("titulo", "")))}</h4><p>{E(str(b.get("texto", "")))}</p>{btn}</div>'
    if t == "resultado":
        oc = " hidden" if b.get("oculto") else ""
        n = len(b.get("linhas", []))
        lin = "".join(f'<div class="{"total" if k == n - 1 and n > 1 else ""}"><span>{E(str(a))}</span><b>{E(str(v))}</b></div>' for k, (a, v) in enumerate(b.get("linhas", [])))
        return f'<div class="cartao resultado" data-alvo="{E(str(b.get("id", "")))}"{oc}><h4>{E(str(b.get("titulo", "Resultado")))}</h4>{lin}</div>'
    if t == "formulario":
        cs = ""
        for c in b.get("campos", []):
            tp, rot, val = c.get("tipo", "texto"), E(str(c.get("rotulo", ""))), E(str(c.get("valor", "")))
            if tp == "select":
                cs += f'<label>{rot}<select>' + "".join(f"<option>{E(str(o))}</option>" for o in c.get("opcoes", [])) + "</select></label>"
            elif tp == "textarea":
                cs += f'<label class="larga">{rot}<textarea rows=3>{val}</textarea></label>'
            elif tp == "checkbox":
                cs += f'<label class="chk"><input type="checkbox" {"checked" if c.get("valor") else ""}><span>{rot}</span></label>'
            else:
                cs += f'<label>{rot}<input type="{ {"numero": "number", "data": "date", "hora": "time"}.get(tp, "text") }" value="{val}" placeholder="{E(str(c.get("dica", "")))}"></label>'
        ac = "".join(f'<button class="btn {"prim" if a.get("primaria") else ""}" {_go(a.get("destino"))}{_na(a)}' + (f' data-sheet="{E(str(a["sheet"]))}"' if a.get("sheet") else "") +
                     f' data-msg="{E(str(a.get("mensagem", "")))}" data-mostrar="{E(str(a.get("mostrar", "")))}">{E(str(a.get("rotulo", "")))}</button>' for a in b.get("acoes", []))
        if not b.get("campos"):
            return f'<form class="form solto" onsubmit="return false"><div class="acoes fixo">{ac}</div></form>'
        return f'<form class="cartao form" onsubmit="return false"><div class="campos">{cs}</div><div class="acoes fixo">{ac}</div></form>'
    if t == "sheet":
        ac = "".join(f'<button class="btn {"prim larg" if a.get("primaria") else "larg"}" {_go(a.get("destino"))} data-msg="{E(str(a.get("mensagem", "")))}" {"data-fechar" if not a.get("destino") else ""}>{E(str(a.get("rotulo", "")))}</button>' for a in b.get("acoes", []))
        return (f'<template id="sh-{E(str(b.get("id", "")))}"><div class="sheet"><div class="al"></div><button class="btn peq" data-fechar>{icone("", "voltar")}Voltar</button><h3>{E(str(b.get("titulo", "")))}</h3><p>{E(str(b.get("texto", "")))}</p><div class="acoes">{ac}</div></div></template>')
    return ""


def montar(projeto, nome, brand, telas, perfis, sem_marca):
    global M
    M = Marca(brand)
    plat = lambda t: "app" if t.get("plataforma") == "app" else "painel"
    SINO.clear()
    for m_ in sorted({plat(t) for t in telas}):
        ja = next((t_ for t_ in telas if plat(t_) == m_ and t_["titulo"].strip().lower() in ("notificações", "notificacoes", "avisos", "alertas")), None)
        if ja:
            SINO[m_] = ja["id"]
            continue
        alvo = [t_ for t_ in telas if plat(t_) == m_ and t_.get("menu", True)][1:5] or [t_ for t_ in telas if plat(t_) == m_][:3]
        SINO[m_] = f"notificacoes-{m_}"
        telas = telas + [{"id": SINO[m_], "titulo": "Notificações", "perfis": sorted({p_ for t_ in telas if plat(t_) == m_ for p_ in t_["perfis"]}, key=perfis.index), "plataforma": m_, "menu": False,
                          "explicacao": {"objetivo": "Central de avisos do sistema (o sino do topo).", "quem": "Todos os perfis",
                                         "regras": ["Cada aviso leva à tela onde a ação acontece.", "Exemplos inferidos das telas do protótipo: a lista real depende das regras de aviso a confirmar."],
                                         "dados": ["Eventos do sistema (fictícios)."], "permissoes": ["Cada perfil vê só os avisos das suas telas."],
                                         "nao_pode": ["Não envia aviso de verdade."]},
                          "blocos": [{"tipo": "lista", "itens": [{"titulo": f"Novidade em {t_['titulo']}", "detalhe": "Exemplo de aviso · a confirmar", "destino": t_["id"], "icone": "sino"} for t_ in alvo]}]}]
    for m_ in sorted({plat(t) for t in telas}):
        telas = telas + [{"id": f"em-construcao-{m_}", "titulo": "Em construção", "perfis": sorted({p_ for t_ in telas if plat(t_) == m_ for p_ in t_["perfis"]}, key=perfis.index), "plataforma": m_, "menu": False,
                          "explicacao": {"objetivo": "Destino provisório de botões e itens cuja tela ainda não foi desenhada neste protótipo.", "quem": "Todos os perfis",
                                         "regras": ["Todo botão leva a algum lugar: sem tela própria, abre esta."], "dados": ["Nenhum."], "permissoes": ["Mesmas da tela de origem."],
                                         "nao_pode": ["Não executa a funcionalidade."]},
                          "blocos": [{"tipo": "vazio", "icone": "ajustes", "titulo": "Tela em construção",
                                      "texto": "Esta funcionalidade faz parte do escopo, mas ainda não foi desenhada neste protótipo."}]}]
    info, menu, ini, paginas = {}, {}, {}, ""
    for pi, p in enumerate(perfis):
        meus = [t for t in telas if p in t["perfis"]]
        menu[p], ini[p] = {}, {}
        for m in ("app", "painel"):
            ts = [t for t in meus if plat(t) == m]
            if not ts:
                continue
            home = next((t for t in ts if t["titulo"].strip().lower() in ("início", "inicio", "home", "resumo", "painel", "dashboard")), ts[0])
            ini[p][m] = home["id"]
            menu[p][m] = [(home["id"], home.get("rotulo_menu", home["titulo"]), icone(home["titulo"], home.get("icone") or ("home" if home["titulo"].strip().lower() in ("início", "inicio", "home") else None)))] + \
                         [(t["id"], t.get("rotulo_menu", t["titulo"]), icone(t["titulo"], t.get("icone"))) for t in ts if t.get("menu", True) and t is not home]
    raizes = {(p, m): {x[0] for x in menu[p].get(m, [])} for p in perfis for m in ("app", "painel")}
    CTX["titulos"] = {t["id"]: t["titulo"] for t in telas}
    notas = {}
    for t in telas:
        m = plat(t)
        info[t["id"]] = {"t": E(t["titulo"]), "plat": m, "pai": t.get("pai", "")}
        ab = next((b for b in t["blocos"] if b.get("tipo") == "abas"), None)
        CTX["filtros_tela"] = [str(x) for x in (ab["itens"] if ab else [])] or (["Todos"] + [str(x) for b_ in t["blocos"] for x in (b_.get("filtros") or [])][:5] if any(b_.get("filtros") for b_ in t["blocos"]) else [])
        CTX.update(perfis=t["perfis"], tid=t["id"], lista=[], aba_ativa=str(ab["itens"][ab.get("ativo", 0)]) if ab and ab.get("itens") else "")
        sheets = "".join(bloco_html(b, m == "app") for b in t["blocos"] if b.get("tipo") == "sheet")
        corpo = "".join(bloco_g(b, m == "app") for b in t["blocos"] if b.get("tipo") != "sheet")
        passos = ""
        if t.get("passo") and t.get("de"):
            passos = '<div class="passos">' + "".join(f'<i class="{"f" if k < int(t["passo"]) else ""}"></i>' for k in range(int(t["de"]))) + "</div>"
        raiz = any(t["id"] in raizes[(p, m)] for p in perfis if p in t["perfis"]) and t.get("menu", True)
        if m == "app":
            topo = (f'<div class="appbar"><button class="ib voltar" aria-label="Voltar">{icone("", "voltar")}</button><span class="nome grande">{E(t["titulo"])}</span><button class="ib" aria-label="Notificações" {_go(SINO.get("app"))}>{icone("", "sino")}</button></div>' if raiz else
                    f'<div class="appbar"><button class="ib voltar" aria-label="Voltar">{icone("", "voltar")}</button><span class="nome">{E(t["titulo"])}</span></div>')
            paginas += f'<section class="tela" id="{E(t["id"])}" hidden>{topo}<div class="conteudo">{passos}{corpo}</div>{sheets}</section>'
        else:
            acoes = "".join(f'<button class="btn {"prim" if a.get("primaria") else ""}" {_go(a.get("destino"))}{_na(a)} data-msg="{E(str(a.get("mensagem", "")))}">{icone(a.get("rotulo", ""), a.get("icone")) if a.get("icone") else ""}{E(str(a.get("rotulo", "")))}</button>' for a in t.get("acoes", []))
            voltar = f'<button class="btn peq voltar" aria-label="Voltar">{icone("", "voltar")}Voltar</button>'
            paginas += (f'<section class="tela" id="{E(t["id"])}" hidden><div class="cab"><div>{voltar}<h1>{E(t["titulo"])}</h1>' + (f'<p class="sub">{E(str(t["subtitulo"]))}</p>' if t.get("subtitulo") else "") +
                        f'</div><div class="acoes">{acoes}</div></div>{passos}{corpo}{sheets}</section>')
        notas[t["id"]] = {"geral": ds_guia.geral(t, CTX), "itens": {f'{t["id"]}-{i + 1}': n for i, n in enumerate(CTX["lista"])}}
    entrar = "".join(
        f'<button class="perfil" data-perfil="{E(p)}">{avatar(p)}<span><b>Entrar como {E(p)}</b>'
        f'<small>{" e ".join(x for x, k in (("App", "app"), ("Painel web", "painel")) if k in ini[p]) or "Acesso"}</small></span>{icone("", "seta", "ic seta")}</button>' for p in perfis)
    css = tokens.bloco_css(brand) + open(os.path.join(AQUI, "ds.css"), encoding="utf8").read()
    js = (open(os.path.join(AQUI, "ds.js"), encoding="utf8").read().replace("__MENU__", json.dumps(menu, ensure_ascii=False))
          .replace("__INI__", json.dumps(ini, ensure_ascii=False)).replace("__TELAS__", json.dumps(info, ensure_ascii=False))
          .replace("__NOTAS__", json.dumps(notas, ensure_ascii=False).replace("</", "<\\/")))
    ctl = ('<div class="ctl"><div class="seg"><button class="alt" data-m="painel">Web</button><button class="alt" data-m="app">Mobile</button></div>'
           f'<button class="btn peq guia-bt" aria-label="Como funciona">{icone("", "ajuda")}<span class="gt">Como funciona</span></button>'
           f'<button class="ib tema" aria-label="Tema">{icone("", "lua")}</button><button class="btn peq trocar">Trocar perfil</button></div>')
    aviso = ('<div class="rodape">Protótipo navegável gerado do dimensionamento: dados fictícios, nenhuma regra executa de verdade.'
             + (' <span class="alerta">Sem referência de branding: paleta neutra. Pedir ao gerente o site ou o PDF do cliente.</span>' if sem_marca else "") + '</div>')
    cor1 = brand.get("cor_primaria") if tokens.COR.match(str(brand.get("cor_primaria", ""))) else tokens.PADRAO
    tema0 = "escuro" if str(brand.get("tema", "")).lower() in ("escuro", "dark") else "claro"
    status = f'<div class="statusbar"><span>9:41</span><span>{icone("", "sinal")}{icone("", "wifi")}{icone("", "bateria")}</span></div>'
    return (f'<!DOCTYPE html><html lang="pt-BR" data-tema="{tema0}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="theme-color" content="{cor1}"><title>Protótipo — {E(projeto)}</title><style>{css}</style></head><body>'
            f'<div id="login"><div class="marca"><div class="logo">{E(nome[:1].upper())}</div><div><h1>{E(nome)}</h1><p>Protótipo navegável para validar telas e jornadas antes do desenvolvimento.</p></div><small style="opacity:.6">Dados fictícios</small></div>'
            f'<div class="entrada"><h2>Entrar</h2><small>Escolha o perfil para explorar o sistema</small>{entrar}{aviso}</div></div>'
            f'<div id="app"><aside id="side"><div class="ws"><div class="lg">{E(nome[:1].upper())}</div><b>{E(nome)}</b>{icone("", "baixo")}</div><nav></nav>'
            f'<div class="eu-c"><div class="avatar ini">?</div><div><b class="quem"></b><small>Dados fictícios</small></div></div></aside>'
            f'<div id="col">{status}<div id="top"><div class="cam" id="cam"></div><span class="sp"></span><div class="busca-t">{icone("", "busca")}<span>Buscar</span><span class="kbd" style="margin-left:auto">Ctrl K</span></div>'
            f'<div class="ib" role="button" aria-label="Notificações" {_go(SINO.get("painel"))}>{icone("", "sino")}<span class="pt"></span></div>{ctl}</div><main id="stage">{paginas}</main>{aviso}<nav id="tabbar"></nav><div class="homeind"></div></div>'
            f'<div id="barra">{ctl}</div></div><div id="veu"></div><div id="toast"></div>'
            f'<aside id="guia-pop" hidden></aside><section id="guia-gav" hidden></section><script>{js}</script></body></html>')
