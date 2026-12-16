#!/usr/bin/env python3
"""Gera o PPT editável da proposta PRO a partir do md de estrutura.
Uso: python3 gerar_pptx.py estrutura.md saida.pptx
Rode validar_proposta.py antes; este script recusa gerar se o impacto da dor estiver pendente.
Dependências: python-pptx, Pillow, numpy. Texto dos títulos: **trecho** vira negrito."""
import os, re, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.dml import MSO_PATTERN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from md_estrutura import parse, pendente

AQUI = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(AQUI, "..", "assets")
PRETO, CLARO, TXT, SEC = "0E0E0E", "F7F6F3", "141414", "4A4843"
LAR_L, LAR_F, LAR_ESC = "F47B28", "E8650A", "A84D0E"
CIN, CIN_C, DIV, BANDA, PEC = "6B6964", "C9C6C0", "CFCCC6", "ECEAE5", "F5BDA1"
FONTE = "Montserrat"
W, H = 1920, 1080
K = 0.62  # px do canvas 1920 -> pt

PDF = False
def px(n): return Inches(n / 144)
def rgb(h): return RGBColor.from_string(h)

def auto(texto, base, cortes):
    """Reduz o tamanho conforme o comprimento. cortes: [(max_chars, fator), ...]"""
    n = len(str(texto))
    for lim, fator in cortes:
        if n <= lim:
            return int(base * fator)
    return int(base * 0.6)

# ---------- fundos gerados (foto + degradê + arcos) ----------
ARCOS = [((120, -10), (260, 280), (420, 640), (330, 1090), (244, 123, 40), 3.0, 1.0),
         ((185, -10), (335, 300), (475, 640), (405, 1090), (247, 246, 243), 1.5, 0.7),
         ((255, -10), (395, 320), (525, 660), (470, 1090), (244, 123, 40), 1.5, 0.6),
         ((335, -10), (455, 330), (565, 700), (535, 1090), (247, 246, 243), 1.0, 0.35)]

def bezier(p0, p1, p2, p3, n=120):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = map(np.array, (p0, p1, p2, p3))
    return ((1 - t) ** 3) * p0 + 3 * ((1 - t) ** 2) * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3

def fundo(tipo, destino, com_foto=False):
    foto = Image.open(os.path.join(ASSETS, "bridge_night.jpg")).convert("RGB")
    r = max(W / foto.width, H / foto.height)
    foto = foto.resize((int(foto.width * r), int(foto.height * r)))
    foto = foto.crop(((foto.width - W) // 2, (foto.height - H) // 2, (foto.width - W) // 2 + W, (foto.height - H) // 2 + H))
    x = np.linspace(0, 1, W)
    if tipo == "capa":
        a = np.interp(x, [0, .36, .68, 1], [.97, .90, .40, .50])
        cor = np.stack([np.interp(x, [0, .68, 1], [14, 14, 232]), np.interp(x, [0, .68, 1], [14, 14, 101]), np.interp(x, [0, .68, 1], [14, 14, 10])], 1)
    else:
        a = np.interp(x, [0, .5, 1], [.97, .93, .86])
        cor = np.tile(np.array([[14, 14, 14]]), (W, 1))
    base = np.array(foto).astype(float)
    ov = cor[None, :, :]
    out = base * (1 - a[None, :, None]) + ov * a[None, :, None]
    if not com_foto:
        out = np.zeros((H, W, 3)) + 14
    img = Image.fromarray(out.astype("uint8")).convert("RGBA")
    S = 2
    layer = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for p0, p1, p2, p3, c, wd, op in ARCOS:
        pts = [(1380 * S + px_ * S, py_ * S) for px_, py_ in bezier(p0, p1, p2, p3)]
        d.line(pts, fill=c + (int(255 * op),), width=max(1, int(wd * S)), joint="curve")
    layer = layer.resize((W, H), Image.LANCZOS)
    img = Image.alpha_composite(img, layer).convert("RGB")
    img.save(destino, quality=90)
    return destino

AV = []  # avisos de conteúdo longo, impressos no fim

_FONTES = {}
def _fonte_medida(tam, bold):
    """Montserrat real, quando instalada, para medir a largura do texto; senão, None (usa fator médio)."""
    chave = (int(tam), bold)
    if chave not in _FONTES:
        f = None
        for cam in ("/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf",
                    os.path.expanduser("~/.fonts/Montserrat-Regular.ttf"), "/usr/share/fonts/truetype/montserrat/Montserrat-Regular.ttf"):
            if os.path.exists(cam):
                try:
                    from PIL import ImageFont
                    f = ImageFont.truetype(cam, max(1, round(tam * 2 * K)))  # tamanho real no canvas: pt = tam*K e 1 pt = 2 px
                    try: f.set_variation_by_name("Bold" if bold else "Regular")
                    except Exception: pass
                except Exception: f = None
                break
        _FONTES[chave] = f
    return _FONTES[chave]

def linhas_reais(texto, w, tam, bold=False):
    """Linhas que o texto ocupa, quebrando por palavra como o PowerPoint, com 4% de margem de segurança."""
    f = _fonte_medida(tam, bold)
    esp = f.getlength(" ") if f else tam * 2 * K * 0.3
    n = 0
    for par in (texto if isinstance(texto, list) else [texto]):
        larg, lin = 0, 1
        for pal in re.sub(r"\*\*", "", str(par)).split():
            lp = (f.getlength(pal) if f else len(pal) * tam * 2 * K * (0.7 if bold else 0.64)) * 1.04 + esp
            if larg + lp - esp > w and larg > 0:
                lin += 1; larg = lp
            else:
                larg += lp
        n += lin
    return n

def est_linhas(texto, w, tam):
    # quebra por palavra, como o PowerPoint faz (antes: só contagem de caracteres, o que cortava texto)
    return linhas_reais(texto, w, tam)

class Deck:
    def __init__(self):
        self.p = Presentation()
        self.p.slide_width, self.p.slide_height = px(W), px(H)
        self.n = 0
        self.tmp = tempfile.mkdtemp()

    def slide(self, bg=None, notas="", com_foto=False):
        s = self.p.slides.add_slide(self.p.slide_layouts[6])
        self.n += 1
        f = s.background.fill; f.solid(); f.fore_color.rgb = rgb("FFFFFF")
        if bg == "escuro":
            f.fore_color.rgb = rgb(PRETO)
        elif bg == "capa":
            s.shapes.add_picture(fundo("capa", os.path.join(self.tmp, f"bg{self.n}.jpg"), com_foto), 0, 0, px(W), px(H))
        s.notes_slide.notes_text_frame.text = notas or ""
        return s

def txt(s, x, y, w, h, texto, tam=24, cor=TXT, bold=False, ital=False, al=PP_ALIGN.LEFT, anc=MSO_ANCHOR.TOP, nome=None, esp=None, ml=2):
    tb = s.shapes.add_textbox(px(x), px(y), px(w), px(h))
    if nome: tb.name = nome
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anc
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    linhas = texto if isinstance(texto, list) else [texto]
    if ml:
        for l in linhas:
            if est_linhas(l, w, tam) > ml:
                AV.append(f"texto passa de {ml} linhas ({est_linhas(l, w, tam)}): \"{str(l)[:60]}...\"; encurtar no md")
    for i, l in enumerate(linhas):
        par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        par.alignment = al
        if esp: par.space_after = Pt(esp)
        for j, parte in enumerate(re.split(r"\*\*", str(l))):
            if parte == "": continue
            r = par.add_run(); r.text = parte
            f = r.font; f.name = FONTE; f.size = Pt(tam * K)
            f.bold = bold or (j % 2 == 1); f.italic = ital; f.color.rgb = rgb(cor)
    return tb

def lista(s, x, y, w, h, itens, tam, cor, esp=8, bold=False):
    """Lista com marcador real e recuo pendurado, numa caixa só: o espaço entre itens fica igual."""
    tb = s.shapes.add_textbox(px(x), px(y), px(w), px(h))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, it in enumerate(itens):
        par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        par.space_after = Pt(esp)
        pPr = par._p.get_or_add_pPr()
        pPr.set("marL", str(px(26))); pPr.set("indent", str(-px(26)))
        bu = pPr.makeelement(qn("a:buChar"), {"char": "•"}); pPr.append(bu)
        r = par.add_run(); r.text = it
        f = r.font; f.name = FONTE; f.size = Pt(tam * K); f.color.rgb = rgb(cor); f.bold = bold
    return tb

def pend(v, padrao="PENDENTE"):
    return padrao if pendente(v) else v

def sem_estilo(sh):
    st = sh._element.find(qn('p:style'))
    if st is not None: sh._element.remove(st)

def forma(s, tipo, x, y, w, h, cor):
    r = s.shapes.add_shape(tipo, px(x), px(y), px(w), px(h))
    r.fill.solid(); r.fill.fore_color.rgb = rgb(cor); r.line.fill.background()
    sem_estilo(r)
    return r

def retang(s, x, y, w, h, cor): return forma(s, MSO_SHAPE.RECTANGLE, x, y, w, h, cor)

def card(s, x, y, w, h, fundo="F5F3EF", borda="DAD6CF", destaque=False):
    r = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, px(x), px(y), px(w), px(h))
    r.adjustments[0] = min(0.5, 28 / max(1, min(w, h)))
    r.fill.solid(); r.fill.fore_color.rgb = rgb(fundo)
    sem_estilo(r)
    r.line.color.rgb = rgb(LAR_F if destaque else borda); r.line.width = Pt(2.25 if destaque else 1)
    return r

def logo(s, x, y, w, h, claro=False):
    s.shapes.add_picture(os.path.join(ASSETS, "logo_white.png" if claro else "logo_dark.png"), px(x), px(y), px(w), px(h))

def moldura(d, s, titulo, fonte="", sub=None, escuro=False):
    """Moldura de template.md. escuro=True é a variação escura (linhas e rodapé claros, logo branco)."""
    c, cs = ("F7F6F3", CIN_C) if escuro else (TXT, CIN)
    if est_linhas(titulo, 1580, 46) > 2:
        AV.append(f"título passa de 2 linhas: \"{titulo[:60]}...\"")
    txt(s, 60, 24, 1580, 116, titulo, 46, c, anc=MSO_ANCHOR.BOTTOM, nome="titulo", ml=0)
    logo(s, 1713, 36, 155, 76, claro=escuro)
    retang(s, 60, 154, 1800, 2, c)
    retang(s, 60, 1018, 1800, 2, c)
    if sub: txt(s, 62, 170, 1700, 40, sub, 26, cs, ml=0)
    if fonte: txt(s, 37, 1032, 1300, 30, "Fonte: " + fonte, 24, cs, ital=True, ml=0)
    txt(s, 1500, 1032, 350, 30, f"Fluxo Consultoria   {d.n - 1}", 24, c, al=PP_ALIGN.RIGHT, ml=0)

TOPO = 250  # início da área de conteúdo (linha + ~90)


MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]

def mes_ano(v):
    """Só mês e ano na capa, qualquer que seja o formato da data."""
    v = (v or "").strip()
    m = re.search(r"(\d{4})-(\d{2})", v)
    if m: return f"{MESES[int(m[2]) - 1]} de {m[1]}"
    m = re.search(r"\d{1,2}/(\d{1,2})/(\d{4})", v)
    if m: return f"{MESES[int(m[1]) - 1]} de {m[2]}"
    m = re.search(r"([A-Za-zçÇ]+)\s+de\s+(\d{4})", v)
    if m: return f"{m[1].lower()} de {m[2]}"
    return v

def seta(s, x1, y1, x2, y2, cor=CIN, wp=2.0, tr=False, ponta=True):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, px(x1), px(y1), px(x2), px(y2))
    c.line.color.rgb = rgb(cor); c.line.width = Pt(wp)
    sem_estilo(c)
    ln = c.line._get_or_add_ln()
    if tr:
        d = OxmlElement("a:prstDash"); d.set("val", "dash"); ln.append(d)
    if ponta:
        t = OxmlElement("a:tailEnd"); t.set("type", "triangle"); t.set("w", "med"); t.set("len", "med"); ln.append(t)
    return c

def poli(s, pts, cor=CIN, wp=2.0, tr=False, ponta=True):
    for i in range(len(pts) - 1):
        seta(s, *pts[i], *pts[i + 1], cor, wp, tr, ponta and i == len(pts) - 2)

def altura(partes, w, tam, lh=1.3):
    """Altura estimada de um bloco de textos. partes: [(texto, escala_do_tamanho)]."""
    return sum(est_linhas(t, w, tam * e) * tam * e * lh for t, e in partes)

def borda_cel(cel, T=None, B=None):
    """Bordas finas só em cima e/ou embaixo da célula (T/B = (cor, espessura_px)). Sem bordas laterais."""
    tcPr = cel._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        for e in tcPr.findall(qn(tag)): tcPr.remove(e)
    idx = 0
    for tag, spec in (("a:lnL", None), ("a:lnR", None), ("a:lnT", T), ("a:lnB", B)):
        ln = OxmlElement(tag)
        if spec:
            ln.set("w", str(int(spec[1] * 914400 / 144))); ln.set("cap", "flat"); ln.set("cmpd", "sng")
            sf = OxmlElement("a:solidFill"); c = OxmlElement("a:srgbClr"); c.set("val", spec[0]); sf.append(c); ln.append(sf)
        else:
            ln.set("w", "0"); ln.append(OxmlElement("a:noFill"))
        tcPr.insert(idx, ln); idx += 1

def tabela_limpa(s, x, y, larg, cabec, linhas, tam=26, tinta=None, max_h=700):
    """Tabela no estilo da proposta real: sem preenchimento, cabeçalho cinza em caixa alta com linha embaixo,
    linhas separadas por fio fino. larg: larguras das colunas (px). linhas: células str ou lista de
    parágrafos (texto, cor, bold, tam). tinta: índice da coluna com fundo claro. Devolve a altura usada."""
    def cel_lin(c):
        return c if isinstance(c, list) else [(str(c), TXT, False, 0)]
    for t in range(tam, 17, -2):
        tam_u = t
        hs = []
        for lin in linhas:
            h = 0
            for j, c in enumerate(lin):
                ps = [(p[0], (p[3] if len(p) > 3 and p[3] else tam_u), bool(p[2])) for p in cel_lin(c)]
                h = max(h, sum(linhas_reais(tx, larg[j] - 36, tz, bold=b_) * tz * 1.3 for tx, tz, b_ in ps) + 44)
            hs.append(max(h, 70 if len(linhas) > 2 else 140))
        if 60 + sum(hs) <= max_h: break
    else:
        AV.append("tabela não cabe na área: reduza o texto das células ou o número de linhas")
    gs = s.shapes.add_table(len(linhas) + 1, len(cabec), px(x), px(y), px(sum(larg)), px(60 + sum(hs)))
    t_ = gs.table
    t_.first_row = False; t_.horz_banding = False
    for j, w in enumerate(larg): t_.columns[j].width = px(w)
    t_.rows[0].height = px(60)
    for i, h in enumerate(hs): t_.rows[i + 1].height = px(h)
    def pinta(c, paras, fundo=None, topo=None, base=None, ancora=MSO_ANCHOR.MIDDLE):
        c.margin_left = c.margin_right = px(18); c.margin_top = c.margin_bottom = px(10)
        c.vertical_anchor = ancora
        if fundo: c.fill.solid(); c.fill.fore_color.rgb = rgb(fundo)
        else: c.fill.background()
        tf = c.text_frame; tf.word_wrap = True
        for k, p in enumerate(paras):
            par = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
            r = par.add_run(); r.text = p[0]
            r.font.name = FONTE; r.font.size = Pt((p[3] if len(p) > 3 and p[3] else tam_u) * K)
            r.font.bold = bool(p[2]); r.font.color.rgb = rgb(p[1])
        borda_cel(c, topo, base)
    for j, hd in enumerate(cabec):
        pinta(t_.cell(0, j), [(hd, LAR_F if (tinta == j) else CIN, True, 20)], fundo=("F1EFEA" if tinta == j else None), base=("141414", 2), ancora=MSO_ANCHOR.BOTTOM)
    for i, lin in enumerate(linhas, 1):
        for j, c in enumerate(lin):
            pinta(t_.cell(i, j), cel_lin(c), fundo=("F1EFEA" if tinta == j else None), base=("D9D6D0", 1))
    return 60 + sum(hs)

def tit(sec, padrao): return sec["kv"].get("titulo") or padrao
def sub(sec): return sec["kv"].get("subtitulo")
def notas(sec): return sec["kv"].get("notas", "")
def fonte(S, sec=None):
    # rodapé só com fonte externa à conversa (CRM, pesquisa, base pública), declarada no próprio slide
    return (sec or {"kv": {}})["kv"].get("fonte", "")

# ---------- slides ----------
def capa(d, S, T):
    m = S["meta"]["kv"]
    foto = m.get("foto_capa", "nao").lower().startswith("s")
    s = d.slide("capa", m.get("notas", ""), com_foto=foto)
    logo(s, 128, 112, 168, 84, claro=True)
    proj = m.get("projeto", T)
    tam = auto(proj, 96, [(22, 1), (40, .75), (70, .62)])
    lin = min(4, est_linhas(proj, 1180, tam * 1.08))
    hb = int(lin * tam * 1.25) + 12
    yb = 690
    yt = yb - hb
    txt(s, 128, max(180, yt - 90), 1180, 34, (m.get("documento") or "Proposta comercial").upper(), 26, "E8E6E1", ml=0)
    txt(s, 128, yt, 1180, hb, proj, tam, "FFFFFF", bold=True, anc=MSO_ANCHOR.BOTTOM, nome="titulo", ml=0)
    retang(s, 128, yb + 22, 560, 3, "FFFFFF")
    subt = m.get("subtitulo") or m.get("cliente", "")
    nl = min(3, est_linhas(subt, 1100, 30))
    txt(s, 128, yb + 56, 1100, nl * 40 + 6, subt, 30, "FFFFFF", ml=3)
    if not pendente(m.get("equipe")):
        txt(s, 128, yb + 56 + nl * 40 + 26, 1100, 70, m["equipe"], 22, CIN_C, ital=True, ml=2)
    rod = ", ".join(x for x in (m.get("local", ""), mes_ano(m.get("data", ""))) if x)
    txt(s, 128, 960, 1100, 34, rod, 24, CIN_C, ital=True, ml=0)

def resumo(d, S):
    r = S["resumo_executivo"]; k = r["kv"]
    s = d.slide(notas=notas(r)); moldura(d, s, tit(r, "O projeto leva o cliente da dor ao resultado em três fases"), fonte(S, r), sub(r))
    cols = [("01", "Exploração", k.get("exploracao")), ("02", "Construção", k.get("construcao")), ("03", "Resolução", k.get("resolucao"))]
    for i, (n, nome, desc) in enumerate(cols):
        x = 64 + i * 590
        card(s, x - 24, TOPO - 20, 560, 490)
        txt(s, x, TOPO, 500, 120, n, 100, LAR_F, bold=True, ml=0)
        txt(s, x, TOPO + 130, 520, 56, nome, 42, TXT, bold=True, ml=0)
        txt(s, x, TOPO + 205, 520, 220, pend(desc), 30, SEC)
    retang(s, 0, 770, W, 248, PRETO)
    dor = k.get("dor") or S.get("problem_statement", {}).get("kv", {}).get("impacto")
    txt(s, 64, 800, 700, 30, "A DOR", 22, LAR_L, bold=True, ml=0)
    txt(s, 64, 842, 860, 160, pend(dor), 28, "FFFFFF")
    retang(s, 960, 815, 2, 170, "3A3A3A")
    txt(s, 1010, 800, 800, 30, "RESULTADO ESPERADO", 22, LAR_L, bold=True, ml=0)
    txt(s, 1010, 842, 820, 160, pend(k.get("resultado_esperado")), 34, PEC, bold=True)

def problem(d, S):
    p = S["problem_statement"]; k = p["kv"]
    s = d.slide("escuro", notas(p)); moldura(d, s, tit(p, "Problem Statement"), fonte(S, p), sub(p), escuro=True)
    st = k.get("statement")
    retang(s, 128, TOPO, 8, 300, LAR_L)
    txt(s, 176, TOPO - 4, 1600, 308, pend(st), auto(st or "", 64, [(80, 1), (130, .82), (200, .68)]), "FFFFFF", bold=True, nome="statement", anc=MSO_ANCHOR.MIDDLE, ml=4)
    if not pendente(k.get("fala")):
        f = k["fala"]; corpo = f.split(" \u2014 ")[0].strip('"\u201c\u201d')
        card(s, 176, 580, 1616, 150, fundo="1B1B1B", borda="3A3A3A")
        txt(s, 210, 600, 1550, 70, "\u201c" + corpo + "\u201d", 30, PEC, ital=True, ml=2)
        if " \u2014 " in f:
            txt(s, 210, 684, 1550, 30, "\u2014 " + f.split(" \u2014 ", 1)[1], 22, CIN_C, ml=0)
    retang(s, 176, 770, 1616, 2, "3A3A3A")
    campos = [("QUEM SOFRE", k.get("quem_sofre"), 176, 320, "FFFFFF", 2), ("O QUE ACONTECE", k.get("o_que_acontece"), 536, 320, "FFFFFF", 2),
              ("COMO SABEREMOS QUE RESOLVEU", k.get("como_saberemos"), 896, 320, "FFFFFF", 2), ("IMPACTO", k.get("impacto"), 1256, 536, PEC, 3)]
    for rot, v, x, w, cor, ml in campos:
        txt(s, x, 790, w, 56, rot, 20, LAR_L, bold=True, ml=2)
        txt(s, x, 856, w, 150, pend(v), 24, cor, bold=(rot == "IMPACTO"), ml=ml)

def agora(d, S):
    a = S["por_que_agora"]; k = a["kv"]
    s = d.slide(notas=notas(a)); moldura(d, s, tit(a, "Esperar custa mais a cada mês"), fonte(S, a), sub(a))
    g = pend(k.get("gancho"))
    txt(s, 64, TOPO + 20, 800, 30, "O GANCHO", 24, LAR_ESC, bold=True, ml=0)
    retang(s, 0, 400, W, 260, LAR_F)
    txt(s, 100, 400, 1720, 260, g, auto(g, 68, [(44, 1), (80, .75), (140, .6)]), "FFFDF9", bold=True, anc=MSO_ANCHOR.MIDDLE, ml=3)
    txt(s, 64, 712, 800, 30, "SE ESPERAR", 24, LAR_ESC, bold=True, ml=0)
    card(s, 44, 750, 1832, 240)
    txt(s, 90, 770, 1740, 200, pend(k.get("consequencia")), 34, TXT, anc=MSO_ANCHOR.MIDDLE)


# ---------- v0.8: voz do cliente, custo da dor, notas do apresentador ----------
def voz(d, S):
    v = S["voz_do_cliente"]
    s = d.slide(notas=notas(v)); moldura(d, s, tit(v, "O que ouvimos de vocês"), fonte(S, v), sub(v))
    falas = v["itens"][:5]; n = max(1, len(falas)); area = 1000 - (TOPO + 30); h = min(260, (area - 24 * (n - 1)) // n)
    for i, f in enumerate(falas):
        y = TOPO + 30 + i * (h + 24)
        card(s, 44, y, 1832, h, destaque=(i == 0))
        txt(s, 90, y, 1740, h, f, auto(f, 38, [(90, 1), (150, .8), (240, .65)]), TXT, anc=MSO_ANCHOR.MIDDLE)

def custo(d, S):
    c = S["custo_da_dor"]; k = c["kv"]
    s = d.slide(notas=notas(c)); moldura(d, s, tit(c, "A dor custa isto por mês, com a conta que fechamos juntos"), fonte(S, c), sub(c))
    card(s, 44, TOPO + 30, 640, 330, destaque=True)
    txt(s, 80, TOPO + 50, 570, 30, "CUSTO DA DOR POR MÊS", 22, LAR_ESC, bold=True, ml=0)
    txt(s, 80, TOPO + 100, 570, 120, pend(k.get("total_mes")), 72, LAR_F, bold=True, anc=MSO_ANCHOR.MIDDLE, ml=0)
    txt(s, 80, TOPO + 240, 570, 100, "Por ano: " + pend(k.get("total_ano")) + "\nSem agir, em 12 meses: " + pend(k.get("nada_12m")), 24, TXT, ml=0)
    linhas = [[l.get("linha", ""), l.get("conta", ""), l.get("valor_mes", "")] for l in c["linhas"][:5]]
    h = tabela_limpa(s, 720, TOPO + 30, [380, 520, 250], ["LINHA", "CONTA", "R$/MÊS"], linhas or [["PENDENTE", "PENDENTE", "PENDENTE"]], tam=26, tinta=2, max_h=360)
    ops = S.get("custo_da_dor", {}).get("itens", [])
    ops = [o.split("|") for o in ops if o.count("|") >= 2][:3]
    if ops:
        y0 = TOPO + 30 + 330 + 40; w = 590
        for i, o in enumerate(ops):
            x = 44 + i * (w + 31)
            card(s, x, y0, w, 250)
            txt(s, x + 30, y0 + 16, w - 60, 40, o[0].strip(), 28, TXT, bold=True, ml=0)
            txt(s, x + 30, y0 + 70, w - 60, 90, o[1].strip(), 44, LAR_F, bold=True, anc=MSO_ANCHOR.MIDDLE, ml=0)
            txt(s, x + 30, y0 + 170, w - 60, 60, "Retorno: " + o[2].strip(), 26, TXT, ml=0)

NOTAS_PADRAO = {
    "meta": "Agenda: primeiro recapitulo o cenário e a conta que fechamos juntos; depois mostro como vamos resolver, como acompanhamos e, por fim, os três caminhos de investimento. Prefiro que seja uma conversa: podem me interromper. Confirmar quem é novo na sala e o papel de cada um na decisão. A proposta só é apresentada a quem decide: conferir que o decisor está presente.",
    "voz_do_cliente": "Essas são falas que ouvimos de vocês. Ainda representam o que vocês vivem? Dar voz ao cliente e autorizar correções.",
    "custo_da_dor": "Esta é a conta que fechamos juntos. A conta tem de ser exatamente a que o cliente aceitou no aprofundamento; se mudou algo, explicar antes de seguir. Perguntar: continua sendo prioridade?",
    "problem_statement": "O compromisso do projeto é este: é isso que vamos medir. Falar pelo que o cliente recebe no fim de cada fase e direcionar o benefício a cada pessoa presente.",
    "fases": "No fim da Construção, a equipe passa a usar o artefato de uso no dia a dia, no lugar de como contorna hoje. Se o cliente comprar só a Exploração, os passos 3 a 5 da gestão da mudança ficam com o cliente: dizer isso.",
    "cronograma": "Cada fase termina com algo na mão de vocês: o Mapa de Decisão, a solução rodando e o indicador medido. Mostrar as reuniões previstas e o ritmo combinado com o cliente.",
    "retorno_de_60_dias": "Sessenta dias depois da entrega, voltamos para medir o indicador com vocês, com o mesmo método da linha de base. Mostrar quem é quem: gerente, consultores e CS (dono do Retorno de 60 dias).",
    "case": "Um case que conversa com o desafio do cliente é este. Ser breve no institucional. Sem case parecido, não invente: usar um case de outra trilha e dizer isso.",
    "investimento": "Antes de mostrar valores, fechar portas: você acredita que esse caminho resolve a dor e chega ao indicador? Você consegue ver a equipe usando o artefato no dia a dia? Mostrar as três opções lado a lado, com prazo, preço e payback; recomendar uma, com o motivo ligado ao ROI. Depois do valor, ficar em silêncio e contar até 5. Não abrir com desconto: se o preço pesar, primeiro trocar de opção. Condição financeira: balancear parcelas e desconto; todo desconto passa pelo coordenador de negócios.",
    "proximos_passos": "Medir temperatura: das três, qual faz mais sentido hoje? Mapear o processo de decisão até a assinatura (aprovação verbal, contrato, assinatura, handover, kickoff) e as objeções: qual a maior barreira, na solução, no medo de errar ou no retorno? Responder receio de resultado com o Retorno de 60 dias. Marcar a data de retorno agora e enviar a proposta, os anexos e a calculadora de ROI no mesmo dia.",
}

def injetar_notas(S):
    """Notas do apresentador (playbook, reunião 3): só entram onde o md não trouxe notas."""
    for chave, nota in NOTAS_PADRAO.items():
        if chave in S:
            kv = S[chave]["kv"]
            if not kv.get("notas"): kv["notas"] = nota
    meta = S.get("meta", {}).get("kv", {})
    dt = meta.get("data_retorno") or meta.get("proxima_reuniao")
    if dt and "proximos_passos" in S and not pendente(dt):
        S["proximos_passos"]["kv"]["notas"] += f" Data de retorno já marcada: {dt}."
    if pendente(meta.get("decisor")):
        AV.append("Meta sem `decisor`: a proposta só é apresentada a quem decide; mapear o decisor e a data da reunião.")

PASSOS_MUDANCA = ["Entender por que mudar", "Querer mudar", "Saber como", "Conseguir fazer", "Manter"]

def abordagem(d, S):
    f = S["fases"]; linhas = f["linhas"]
    gm = S.get("gestao_da_mudanca", {"linhas": [], "kv": {}})
    passos = gm["linhas"][:5]
    s = d.slide(notas=notas(f)); moldura(d, s, tit(f, "Três fases levam o cliente do diagnóstico ao resultado medido"), fonte(S, f), sub(f))
    cores = ["E8650A", "F07C2E", "F29A63"]
    hc = 250 if passos else 300
    for i, r in enumerate(linhas[:3]):
        x = 64 + i * 590
        forma(s, MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.CHEVRON, x, TOPO, 580, 110, cores[i])
        txt(s, x + (50 if i == 0 else 85), TOPO, 90, 110, str(i + 1), 52, "FFFFFF", bold=True, anc=MSO_ANCHOR.MIDDLE, ml=0)
        txt(s, x + (140 if i == 0 else 175), TOPO, 380, 110, r.get("fase", ""), 36, "FFFFFF", bold=True, anc=MSO_ANCHOR.MIDDLE, ml=0)
        card(s, x, TOPO + 135, 560, hc)
        txt(s, x + 28, TOPO + 158, 500, 30, "O CLIENTE RECEBE", 20, CIN, bold=True, ml=0)
        txt(s, x + 28, TOPO + 200, 504, hc - 80, pend(r.get("o_cliente_recebe")), 28, TXT, ml=3)
    if passos:
        # gestão da mudança em cinco passos, cada um ligado ao momento do projeto
        y0 = TOPO + 135 + hc + 40
        txt(s, 64, y0, 1700, 34, gm["kv"].get("titulo_faixa") or "A gestão da mudança acompanha o projeto inteiro, em cinco passos", 26, TXT, bold=True, ml=1)
        esc = ["F5BDA1", "F2A673", "F29A63", "F07C2E", "E8650A"]
        bw, gap = 356, -12
        yc = y0 + 52
        for i, r in enumerate(passos):
            x = 64 + i * (bw + gap)
            forma(s, MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.CHEVRON, x, yc, bw, 74, esc[i])
            nome = r.get("passo") or PASSOS_MUDANCA[i]
            txt(s, x + (24 if i == 0 else 50), yc, bw - (70 if i == 0 else 96), 74, nome, 22, TXT if i < 3 else "FFFFFF", bold=True, al=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE, ml=2)
            xt = x + (10 if i == 0 else 34)
            txt(s, xt, yc + 90, bw - 58, 28, (r.get("quando") or "").upper(), 18, LAR_ESC, bold=True, ml=1)
            txt(s, xt, yc + 122, bw - 58, 76, pend(r.get("o_que_fazemos")), 21, SEC, ml=3)
    else:
        txt_gm = f["kv"].get("gestao_da_mudanca")
        AV.append("Fases: sem a seção 'Gestão da mudança' (5 passos); o slide sai só com a linha de texto")
        if txt_gm:
            retang(s, 64, 790, 1730, 180, BANDA); retang(s, 64, 790, 8, 180, LAR_F)
            txt(s, 100, 815, 900, 30, "GESTÃO DA MUDANÇA", 20, LAR_ESC, bold=True, ml=0)
            txt(s, 100, 860, 1660, 100, txt_gm, 28, TXT)

def ferramentas(d, S):
    f = S["ferramentas_da_trilha"]
    s = d.slide(notas=notas(f)); moldura(d, s, tit(f, "As ferramentas da trilha atacam a causa da dor"), fonte(S, f), sub(f))
    for i, r in enumerate(f["linhas"][:3]):
        y = TOPO + i * 245
        card(s, 64, y - 14, 1730, 220)
        txt(s, 100, y - 8, 180, 170, f"{i+1}", 130, LAR_F, bold=True, ml=0)
        txt(s, 290, y + 10, 1450, 56, r.get("ferramenta", ""), 42, TXT, bold=True, ml=0)
        txt(s, 290, y + 80, 1450, 110, r.get("o_que_faz", ""), 30, SEC)

def cronograma(d, S):
    c = S["cronograma"]; linhas = c["linhas"]
    fim = max([int(r["fim"]) for r in linhas if r.get("fim", "").isdigit()] or [1])
    s = d.slide(notas=notas(c)); moldura(d, s, tit(c, "O cronograma entrega a primeira decisão cedo e fecha no uso"), fonte(S, c), sub(c))
    x0, larg = 440, 1350; sem = larg / fim
    passo = 1 if fim <= 14 else 2
    for w in range(0, fim + 1, passo):
        txt(s, x0 + w * sem - 30, TOPO - 8, 60, 28, str(w), 20, CIN, al=PP_ALIGN.CENTER, ml=0)
        retang(s, x0 + w * sem, TOPO + 26, 1, 650, "E6E3DE")
    txt(s, 64, TOPO - 8, 340, 28, "SEMANAS", 20, CIN, bold=True, ml=0)
    cores = ["E8650A", "F07C2E", "F29A63"]
    for i, r in enumerate(linhas[:3]):
        y = TOPO + 50 + i * 205
        txt(s, 64, y + 6, 340, 60, r.get("fase", ""), 34, TXT, bold=True, ml=0)
        if r.get("inicio", "").isdigit():
            a, b = int(r["inicio"]), int(r["fim"])
            retang(s, x0 + a * sem, y, max((b - a) * sem, 12), 80, cores[i])
            txt(s, x0 + a * sem + 16, y, 420, 80, f"semana {a} a {b}", 26, "FFFFFF", bold=True, anc=MSO_ANCHOR.MIDDLE, ml=0)
        card(s, x0 - 16, y + 92, larg + 32, 96)
        txt(s, x0, y + 98, larg, 36, "Reuniões: " + pend(r.get("reunioes")), 24, SEC, ml=1)
        forma(s, MSO_SHAPE.DIAMOND, x0, y + 146, 24, 24, LAR_F)
        txt(s, x0 + 40, y + 142, larg - 40, 36, pend(r.get("marcos")), 24, TXT, bold=True, ml=1)
    card(s, 64, 922, 1730, 70, fundo=CLARO, destaque=True)
    forma(s, MSO_SHAPE.DIAMOND, 90, 944, 26, 26, LAR_F)
    txt(s, 132, 922, 1640, 70, "Retorno de 60 dias: 60 dias após a entrega, voltamos para medir o resultado", 26, TXT, bold=True, anc=MSO_ANCHOR.MIDDLE, ml=1)


def tabela(s, x, y, w, cabec, larguras, linhas, tam=24, alt=96):
    n = len(linhas) + 1
    gs = s.shapes.add_table(n, len(cabec), px(x), px(y), px(w), px(54 + alt * len(linhas)))
    t = gs.table
    for j, lw in enumerate(larguras): t.columns[j].width = px(lw)
    t.rows[0].height = px(54)
    for i in range(1, n): t.rows[i].height = px(alt)
    def cel(c, texto, cor, fundo, bold=False, tamc=tam):
        c.fill.solid(); c.fill.fore_color.rgb = rgb(fundo)
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        c.margin_left = c.margin_right = px(16); c.margin_top = c.margin_bottom = px(8)
        tf = c.text_frame; tf.word_wrap = True
        p = tf.paragraphs[0]; r = p.add_run(); r.text = str(texto)
        r.font.name = FONTE; r.font.size = Pt(tamc * K); r.font.bold = bold; r.font.color.rgb = rgb(cor)
    for j, h in enumerate(cabec): cel(t.cell(0, j), h, LAR_L if j == len(cabec) - 1 else "F7F6F3", TXT, True, 22)
    for i, lin in enumerate(linhas, 1):
        fundo = "FFFFFF" if i % 2 else BANDA
        for j, v in enumerate(lin):
            cel(t.cell(i, j), v, LAR_ESC if j == 0 else (TXT if j == 1 else SEC), fundo, bold=(j <= 1))
    return t

def entregaveis(d, S):
    e = S["entregaveis"]; lin = e["linhas"]
    if len(lin) > 7: AV.append("Entregáveis: mais de 7 linhas; só as 7 primeiras entram na tabela")
    lin = lin[:7]
    s = d.slide(notas=notas(e)); moldura(d, s, tit(e, "Cada etapa termina em um entregável com critério de aceite"), fonte(S, e), sub(e))
    tem_rec = any(not pendente(r.get("o_que_recebe")) for r in lin)
    cab = ["", "ENTREGA"] + (["O QUE O CLIENTE RECEBE"] if tem_rec else []) + ["CRITÉRIO DE ACEITE", "FASE"]
    larg = [100, 520] + ([520] if tem_rec else []) + ([560] if not tem_rec else 400) + [190 if tem_rec else 250]
    larg[-2] = 1730 - sum(larg) + larg[-2]
    linhas = []
    for i, r in enumerate(lin, 1):
        nome = r.get("entregavel", "") + ("  (artefato de uso)" if r.get("artefato_de_uso", "").lower().startswith("s") else "")
        linhas.append([[(f"{i:02d}", LAR_F, True, 34)], [(nome, TXT, True, 0)]] + ([[(pend(r.get("o_que_recebe")), SEC, False, 0)]] if tem_rec else []) + [[(pend(r.get("criterio_de_aceite")), SEC, False, 0)], [(r.get("fase", ""), LAR_F, True, 0)]])
    tabela_limpa(s, 64, TOPO, larg, cab, linhas, tam=26, max_h=730)

def retorno(d, S):
    r = S["retorno_de_60_dias"]; k = r["kv"]
    s = d.slide(notas=notas(r)); moldura(d, s, tit(r, "60 dias após a entrega, voltamos para medir se o resultado se sustenta"), fonte(S, r), sub(r))
    lin = r["linhas"] or [dict(indicador=k.get("indicador"), valor_de_partida=k.get("valor_de_partida"), meta=k.get("meta"), como_medir=k.get("como_medir"), quem_mede=k.get("quem_mede"))]
    larg = [460, 400, 400, 470]
    x0 = 64
    # linha do tempo: imersão, fim do projeto, 60 dias depois
    ytl = TOPO + 8
    retang(s, x0, ytl + 8, 1730, 2, TXT)
    xs = [x0 + larg[0], x0 + larg[0] + larg[1], x0 + larg[0] + larg[1] + larg[2]]
    for j, xx in enumerate(xs):
        forma(s, MSO_SHAPE.OVAL, xx - 4, ytl, 18, 18, LAR_F if j == 2 else TXT)
    linhas = []
    for x in lin[:3]:
        linhas.append([[(pend(x.get("indicador")), LAR_ESC, True, 30), ("Quem mede: " + pend(x.get("quem_mede")), CIN, False, 20)],
                       [(pend(x.get("valor_de_partida")), SEC, False, 0)], [(pend(x.get("meta")), SEC, False, 0)],
                       [(pend(x.get("como_medir")), TXT, False, 0)]])
    cab = ["INDICADOR", "LINHA DE BASE · NA IMERSÃO", "META · AO FIM DO PROJETO", "60 DIAS APÓS A ENTREGA · COMO MEDIR"]
    texto = k.get("retorno_texto") or "Voltamos 60 dias depois da entrega para medir o indicador com o mesmo método da linha de base e registrar o resultado com o cliente."
    hc = int(altura([(texto, 1)], 1650, 28)) + 110
    yc = 995 - hc
    h = tabela_limpa(s, x0, ytl + 40, larg, cab, linhas, tam=30, tinta=3, max_h=yc - (ytl + 40) - 30)
    card(s, 64, yc, 1730, hc, fundo="F5F3EF")
    retang(s, 64, yc + 18, 8, hc - 36, LAR_F)
    txt(s, 108, yc + 22, 1650, 30, "COMO FUNCIONA O RETORNO", 20, LAR_ESC, bold=True, ml=0)
    txt(s, 108, yc + 64, 1650, hc - 80, texto, 28, TXT, ml=3)

def case(d, S):
    c = S["case"]; k = c["kv"]
    s = d.slide(notas=notas(c)); moldura(d, s, tit(c, "Um projeto parecido mostra o caminho"), fonte(S, c), sub(c))
    for i, (rot, ch) in enumerate([("CLIENTE OU SEGMENTO", "cliente"), ("PROBLEMA", "problema"), ("O QUE FOI FEITO", "feito"), ("O QUE MUDOU", "mudou")]):
        x = 64 + i * 440
        card(s, x, TOPO, 410, 680, destaque=(i == 3))
        txt(s, x + 26, TOPO + 36, 360, 30, rot, 20, LAR_ESC if i == 3 else CIN, bold=True, ml=0)
        txt(s, x + 26, TOPO + 86, 360, 560, pend(k.get(ch)), 26, TXT, bold=(i == 3), ml=4)

OPCOES = ["Exploração", "Construção", "Resolução"]

def investimento(d, S):
    """Três cards; a opção recomendada (Construção, por padrão) em card escuro e mais alto."""
    iv = S["investimento"]; linhas = iv["linhas"][:3]
    s = d.slide(notas=notas(iv)); moldura(d, s, tit(iv, "Três opções, da Exploração à Resolução, e a **Construção** é a que recomendamos"), fonte(S, iv), sub(iv))
    rec_i = next((i for i, r in enumerate(linhas) if r.get("recomendada", "").lower().startswith("s")), 1)
    for i, r in enumerate(linhas):
        rec = i == rec_i
        x0 = 64 + i * 590; w0 = 560; x = x0 + 40; w = w0 - 80
        y0 = TOPO - 40 if rec else TOPO + 10; h0 = 700 if rec else 650
        fundo_c = PRETO if rec else "F3F0EB"
        c = r_ = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, px(x0), px(y0), px(w0), px(h0))
        c.adjustments[0] = 0.025; c.fill.solid(); c.fill.fore_color.rgb = rgb(fundo_c); c.line.fill.background(); sem_estilo(c)
        cor_t, cor_s, cor_off = ("FFFFFF", "C9C6C0", "2A2928") if rec else (TXT, SEC, "D9D3CB")
        yy = y0 + 34
        if rec:
            txt(s, x, yy, w, 30, iv["kv"].get("rotulo_recomendada") or "Recomendada", 22, LAR_L, bold=True, ml=1)
            yy += 44
        wb = (w - 2 * 14) / 3
        for k in range(3):
            forma(s, MSO_SHAPE.ROUNDED_RECTANGLE, x + k * (wb + 14), yy, wb, 16, LAR_F if k <= i else cor_off)
        yy += 44
        txt(s, x, yy, w, 60, (r.get("opcao") or OPCOES[i]).upper(), 44, cor_t, bold=True, ml=1)
        yy += 70
        if not pendente(r.get("inclui")):
            txt(s, x, yy, w, 32, r["inclui"], 24, LAR_L if rec else LAR_ESC, bold=True, ml=1)
            yy += 44
        itens = [t_.strip() for t_ in pend(r.get("escopo")).split(";") if t_.strip()][:4]
        if itens:
            disp = (y0 + h0 - 262) - yy
            for tz in (23, 21, 19, 17):  # reduz até caber no card, sem invadir o investimento
                need = sum(linhas_reais(it, w - 26, tz) * tz * 2 * K * 1.25 for it in itens) + (len(itens) - 1) * 16
                if need <= disp: break
            else:
                AV.append(f"Investimento '{r.get('opcao')}': escopo longo demais para o card; encurtar os itens")
            lista(s, x, yy, w, disp, itens, tz, cor_s, esp=8)
        yb = y0 + h0 - 250
        retang(s, x, yb, w, 1, "3A3A3A" if rec else "D9D3CB")
        txt(s, x, yb + 18, w, 28, "INVESTIMENTO", 18, cor_s, bold=True, ml=0)
        v = pend(r.get("valor"))
        txt(s, x, yb + 50, w, 76, v, auto(v, 60, [(10, 1), (16, .8), (40, .55)]), LAR_L if rec else LAR_F, bold=True, ml=1)
        mens = r.get("mensalidade")
        if not pendente(mens):
            txt(s, x, yb + 124, w, 30, "+ " + mens, 24, cor_t, bold=True, ml=1)
        par = pend(r.get("parcelas"))
        par = par if pendente(r.get("parcelas")) else par.replace("/", "% · ") + "%"
        for xx, ww, rot, val in ((x, w * .45, "Prazo", pend(r.get("prazo"))), (x + w * .45, w * .55, "Parcelas por marco", par)):
            txt(s, xx, yb + 160, ww - 10, 26, rot, 19, cor_s, ml=1)
            txt(s, xx, yb + 188, ww - 8, 62, val, 22, LAR_L if rec else LAR_ESC, bold=True, ml=2)
    rod = []
    ops = [i.split(" | ") for i in iv["itens"] if i.upper().startswith("OPCIONAL | ")]
    if ops:
        rod.append("Opcionais: " + "; ".join(f"{o[1]} ({', '.join(x for x in o[2:4] if x)})" for o in ops))
    if not pendente(iv["kv"].get("validade")):
        rod.append("Proposta válida até " + iv["kv"]["validade"])
    if rod:
        txt(s, 64, 926, 1790, 80, "  ·  ".join(rod), 21, CIN, ital=True, ml=2)

def fora(d, S):
    f = S["fora_do_escopo"]; pr = S.get("premissas", {"itens": [], "kv": {}})
    s = d.slide(notas=notas(f)); moldura(d, s, tit(f, "O que fica de fora e o que precisamos do cliente para o prazo valer"), fonte(S, f), sub(f))
    esq, dire = f["itens"], (pr["itens"] or ["PENDENTE"])
    AREA = 730
    wl, wr = 880, 720
    def tit_corpo(it):
        a, _, b = it.partition(" | ")
        return (a, b)
    # tamanho que cabe nas duas colunas
    for tam in range(34, 17, -2):
        hl = sum(altura([(tit_corpo(i)[0], 1)] + ([(tit_corpo(i)[1], .85)] if tit_corpo(i)[1] else []), wl - 10, tam) + 36 for i in esq) + 60
        hr = sum(altura([(i, 1)], wr - 110, tam) + 26 for i in dire) + 150
        if max(hl, hr) <= AREA: break
    else:
        AV.append("Fora do escopo e premissas: texto longo demais, reduza os itens")
    txt(s, 64, TOPO, wl, 30, "FORA DO ESCOPO", 22, CIN, bold=True, ml=0)
    y = TOPO + 56
    for n, it in enumerate(esq):
        a, b = tit_corpo(it)
        retang(s, 64, y - 12, wl, 1, "D9D6D0")
        forma(s, MSO_SHAPE.OVAL, 64, y + 6, 14, 14, CIN_C)
        h = altura([(a, 1)] + ([(b, .85)] if b else []), wl - 50, tam)
        txt(s, 100, y, wl - 40, est_linhas(a, wl - 40, tam) * tam * 1.3 + 4, a, tam, TXT, bold=True, ml=0)
        if b: txt(s, 100, y + est_linhas(a, wl - 40, tam) * tam * 1.3 + 2, wl - 40, est_linhas(b, wl - 40, tam * .85) * tam * .85 * 1.3 + 4, b, int(tam * .85), CIN, ml=0)
        y += h + 36
    xp = 1010
    hp = min(AREA, max(hr, hl, 440))
    retang(s, xp, TOPO, 846, hp, PRETO)
    txt(s, xp + 44, TOPO + 36, 700, 30, "PREMISSAS", 22, LAR_L, bold=True, ml=0)
    y = TOPO + 100
    rom = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x"]
    for n, it in enumerate(dire):
        txt(s, xp + 44, y, 110, tam * 1.3 + 6, "(" + rom[min(n, 9)] + ")", tam, LAR_L, bold=True, ital=True, ml=0)
        h = est_linhas(it, wr - 110, tam) * tam * 1.3
        txt(s, xp + 160, y, wr - 110, h + 4, it, tam, "FFFFFF", ml=0)
        y += h + 26

def proximos(d, S):
    """Moldura escura, passos datados à esquerda e painel laranja com a decisão à direita."""
    p = S["proximos_passos"]; k = p["kv"]
    s = d.slide("escuro", notas(p))
    moldura(d, s, tit(p, "Próximos passos: **qual opção e quando começamos**"), fonte(S, p), sub(p), escuro=True)
    st = S.get("problem_statement", {}).get("kv", {}).get("statement")
    y = TOPO - 30
    if not pendente(st):
        txt(s, 87, y, 900, 26, "O PROBLEMA QUE VAMOS RESOLVER", 19, CIN_C, bold=True, ml=0)
        txt(s, 87, y + 34, 960, 84, st, 23, PEC, ital=True, ml=3)
        y += 140
    passos = p["linhas"][:4]
    for r in passos:
        retang(s, 87, y, 960, 1, "3A3A3A")
        txt(s, 87, y + 22, 260, 70, (r.get("quando") or "").upper(), 26, LAR_L, bold=True, ml=2)
        txt(s, 380, y + 20, 667, 40, pend(r.get("passo")), 28, "FFFFFF", bold=True, ml=1)
        txt(s, 380, y + 62, 667, 60, r.get("detalhe", ""), 21, CIN_C, ml=2)
        y += 140
    if passos: retang(s, 87, y, 960, 1, "3A3A3A")
    # painel laranja
    xp, yp, wp, hp = 1100, TOPO - 30, 732, 690
    c = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, px(xp), px(yp), px(wp), px(hp))
    c.adjustments[0] = 0.025; c.fill.solid(); c.fill.fore_color.rgb = rgb(LAR_F); c.line.fill.background(); sem_estilo(c)
    xi, wi = xp + 44, wp - 88
    txt(s, xi, yp + 36, wi, 120, k.get("titulo_painel") or "PARA COMEÇAR, PRECISAMOS DE", 44, PRETO, bold=True, ml=2)
    yi = yp + 196
    prec = [i.split(" | ", 1)[1] for i in p["itens"] if i.upper().startswith("PRECISAMOS | ")]
    if not prec: prec = [pend(k.get("decisao"))]
    for it in prec[:4]:
        nl = linhas_reais(it, wi - 28, 26, bold=True)
        forma(s, MSO_SHAPE.OVAL, xi + 2, yi + 14, 8, 8, PRETO)
        txt(s, xi + 28, yi, wi - 28, nl * 35 + 4, it, 26, PRETO, bold=True, ml=3)
        yi += nl * 35 + 18
    cont = [c_.split(" | ") for c_ in p["itens"] if c_.upper().startswith("CONTATO | ")] or [["CONTATO", pend(k.get("contato"))]]
    yc = yp + hp - 170
    retang(s, xi, yc, wi, 2, PRETO)
    n = min(2, len(cont)); wc = wi / n
    for i, c_ in enumerate(cont[:2]):
        xx = xi + i * wc
        txt(s, xx, yc + 22, wc - 20, 26, c_[0].upper(), 18, PRETO, bold=True, ml=1)
        if len(c_) > 1: txt(s, xx, yc + 52, wc - 20, 36, c_[1], 26, PRETO, bold=True, ml=1)
        txt(s, xx, yc + 94, wc - 20, 50, "  ·  ".join(c_[2:4]), 19, "3B1A04", ml=2)
    if not pendente(k.get("validade")):
        txt(s, xp, yp + hp + 14, wp, 30, "Proposta válida até " + k["validade"], 20, CIN_C, ital=True, ml=1)


# ---------- diagramas (seções "## Diagrama 1", "## Diagrama 2" do md; campo tipo) ----------
def _lin(sec, chave, n):
    return [r for r in sec["linhas"][:n]]

def _sim(v): return str(v or "").strip().lower().startswith("s")

def dg_fluxo(s, sec):
    k = sec["kv"]; nos = sec["linhas"][:6]; n = max(1, len(nos))
    gap = 70; bw = (1730 - gap * (n - 1)) / n; bh = 160; y = TOPO + 190
    for i, r in enumerate(nos):
        x = 64 + i * (bw + gap); dest = _sim(r.get("destaque"))
        card(s, x, y, bw, bh, fundo=PRETO if dest else "FFFFFF", borda=PRETO if dest else "8F8C85")
        txt(s, x + 18, y + 20, bw - 36, bh - 66, r.get("no", ""), 26, "FFFFFF" if dest else TXT, bold=True, ml=3)
        txt(s, x + 18, y + bh - 44, bw - 36, 30, r.get("area", ""), 20, CIN_C if dest else CIN, ml=1)
        if i: seta(s, x - gap + 10, y + bh / 2, x - 10, y + bh / 2, TXT, 2.25)
    cx = lambda i: 64 + (int(i) - 1) * (bw + gap) + bw / 2
    de, pa = k.get("retorno_de", ""), k.get("retorno_para", "")
    if de.isdigit() and pa.isdigit() and 1 <= int(de) <= n and 1 <= int(pa) <= n:
        poli(s, [(cx(de), y), (cx(de), y - 90), (cx(pa), y - 90), (cx(pa), y - 6)], LAR_F, 2.25, True)
        txt(s, min(cx(de), cx(pa)), y - 150, abs(cx(de) - cx(pa)), 40, k.get("retorno_texto", ""), 24, LAR_ESC, ital=True, al=PP_ALIGN.CENTER, ml=1)
    dd = k.get("desvio_de", "")
    if dd.isdigit() and 1 <= int(dd) <= n:
        yb = y + bh + 150; wb = bw + 40
        retang(s, cx(dd) - wb / 2, yb, wb, 100, LAR_F)
        txt(s, cx(dd) - wb / 2 + 16, yb, wb - 32, 100, k.get("desvio_no", ""), 24, "FFFFFF", bold=True, anc=MSO_ANCHOR.MIDDLE, ml=2)
        seta(s, cx(dd), y + bh + 6, cx(dd), yb - 4, LAR_F, 2.25, True)
        txt(s, cx(dd) + 16, y + bh + 50, 420, 34, k.get("desvio_texto", ""), 22, LAR_ESC, ital=True, ml=1)
        dp = k.get("desvio_para", "")
        if dp.isdigit() and 1 <= int(dp) <= n:
            poli(s, [(cx(dd) + wb / 2, yb + 50), (cx(dp), yb + 50), (cx(dp), y + bh + 6)], LAR_F, 2.25, True, True)
            for sg in s.shapes: pass
    if k.get("nota"):
        txt(s, 1300, 760, 556, 200, k["nota"], 22, CIN, ml=5)

def dg_antes_depois(s, sec):
    k = sec["kv"]; org = sec["linhas"][:3]; n = max(1, len(org))
    txt(s, 64, TOPO, 1100, 28, (k.get("rotulo_antes") or "HOJE").upper(), 22, CIN, bold=True, ml=0)
    wc = (1130 - 30 * (n - 1)) / n
    for i, r in enumerate(org):
        x = 64 + i * (wc + 30)
        retang(s, x, TOPO + 46, wc, 70, PRETO)
        txt(s, x + 20, TOPO + 46, wc - 40, 70, r.get("nome", ""), 26, "FFFFFF", bold=True, anc=MSO_ANCHOR.MIDDLE, ml=1)
        retang(s, x, TOPO + 116, wc, 400, "FFFFFF")
        card(s, x, TOPO + 116, wc, 400, fundo="FFFFFF", borda="CFCCC6")
        its = [t.strip() for t in r.get("itens", "").split(";") if t.strip()]
        txt(s, x + 22, TOPO + 140, wc - 44, 360, ["•  " + t for t in its], 24, TXT, esp=14, ml=3)
    seta(s, 1220, TOPO + 316, 1300, TOPO + 316, LAR_F, 3)
    txt(s, 1330, TOPO, 520, 28, (k.get("rotulo_depois") or "DECISÃO").upper(), 22, CIN, bold=True, ml=0)
    retang(s, 1330, TOPO + 46, 526, 470, PRETO)
    txt(s, 1366, TOPO + 76, 454, 60, k.get("depois_nome", ""), 38, LAR_L, bold=True, ml=1)
    txt(s, 1366, TOPO + 156, 454, 220, k.get("depois_texto", ""), 24, "FFFFFF", ml=6)
    txt(s, 1366, TOPO + 390, 454, 110, k.get("depois_nota", ""), 21, CIN_C, ml=3)
    if k.get("rodape"):
        txt(s, 64, TOPO + 560, 1700, 100, k["rodape"], 26, TXT, bold=True, ml=2)

def dg_barras(s, sec):
    k = sec["kv"]; lin = sec["linhas"][:7]
    mx = max([float(re.sub(r"[^0-9.]", "", r.get("valor", "0")) or 0) for r in lin] + [1])
    y = TOPO + 20; ph = min(110, 560 // max(1, len(lin)))
    for r in lin:
        v = float(re.sub(r"[^0-9.]", "", r.get("valor", "0")) or 0); fora_ = _sim(r.get("fora"))
        txt(s, 64, y, 380, ph - 20, r.get("rotulo", ""), 24, TXT, bold=True, al=PP_ALIGN.RIGHT, anc=MSO_ANCHOR.MIDDLE, ml=2)
        wbar = max(30, 560 * v / mx)
        b = retang(s, 470, y + 10, wbar, ph - 40, LAR_F)
        if fora_:
            b.fill.patterned(); b.fill.pattern = MSO_PATTERN.WIDE_UPWARD_DIAGONAL
            b.fill.fore_color.rgb = rgb(CIN_C); b.fill.back_color.rgb = rgb("FFFFFF")
            b.line.color.rgb = rgb(CIN_C); b.line.width = Pt(1)
        txt(s, 470 + wbar + 16, y + 6, 420, ph - 32, r.get("texto") or r.get("valor", ""), 22, CIN if fora_ else TXT, anc=MSO_ANCHOR.MIDDLE, ml=2)
        y += ph
    if k.get("total"):
        retang(s, 64, y + 14, 1010, 2, TXT)
        txt(s, 64, y + 30, 1010, 50, k["total"], 28, TXT, bold=True, ml=2)
    if k.get("nota"):
        txt(s, 64, y + 100, 1010, 70, k["nota"], 21, CIN, ital=True, ml=2)
    if sec["itens"]:
        txt(s, 1170, TOPO + 20, 686, 28, (k.get("rotulo_lista") or "FICA FORA E POR QUÊ").upper(), 22, CIN, bold=True, ml=0)
        yy = TOPO + 76
        for it in sec["itens"][:4]:
            a, _, b = it.partition(" | ")
            txt(s, 1170, yy, 686, 36, a, 25, TXT, bold=True, ml=1)
            nb = est_linhas(b, 686, 21)
            txt(s, 1170, yy + 40, 686, nb * 28 + 4, b, 21, CIN, ml=3)
            yy += 40 + nb * 28 + 34

def dg_blocos(s, sec):
    k = sec["kv"]; bl = sec["linhas"][:10]; cols = 5 if len(bl) > 6 else max(1, len(bl))
    gap = 24; bw = (1730 - gap * (cols - 1)) / cols; bh = 150
    cor_n = {"alta": LAR_F, "media": CIN, "média": CIN, "baixa": "8F8C85"}
    for i, r in enumerate(bl):
        x = 64 + (i % cols) * (bw + gap); y = TOPO + 30 + (i // cols) * 260
        dest = _sim(r.get("destaque"))
        card(s, x, y, bw, bh, fundo=PRETO if dest else "FFFFFF", borda=PRETO if dest else "8F8C85")
        txt(s, x + 18, y + 12, 60, 40, str(i + 1), 30, LAR_L if dest else LAR_F, bold=True, ml=0)
        txt(s, x + 18, y + 54, bw - 36, bh - 66, r.get("bloco", ""), 24, "FFFFFF" if dest else TXT, bold=True, ml=3)
        nv = r.get("nivel", "")
        txt(s, x, y + bh + 10, bw, 30, nv.upper(), 21, cor_n.get(nv.lower(), CIN), bold=True, ml=0)
    yn = TOPO + 30 + ((len(bl) - 1) // cols + 1) * 260 + 10
    if k.get("nota_titulo") or k.get("nota_texto"):
        retang(s, 64, yn, 6, 150, LAR_F)
        txt(s, 100, yn, 1700, 40, k.get("nota_titulo", ""), 28, TXT, bold=True, ml=1)
        txt(s, 100, yn + 48, 1700, 100, k.get("nota_texto", ""), 24, SEC, ml=3)
    if k.get("legenda"):
        txt(s, 64, 950, 1730, 34, k["legenda"], 20, CIN, ital=True, ml=1)

def dg_caminho(s, sec):
    k = sec["kv"]; et = sec["linhas"][:9]
    pess = []
    for r in et:
        if r.get("pessoa") not in [p[0] for p in pess]: pess.append((r.get("pessoa"), r.get("area", "")))
    n = len(et); lh = min(100, 600 // max(1, len(pess)))
    x0, x1 = 560, 1460
    y0 = TOPO + 50
    for j, (nm, ar) in enumerate(pess):
        y = y0 + j * lh
        if j % 2 == 0: retang(s, 64, y, 1400, lh, "F3F1EC")
        txt(s, 84, y + 10, 440, 36, nm or "", 24, TXT, bold=True, ml=1)
        txt(s, 84, y + 46, 440, 30, ar or "", 20, CIN, ml=1)
    px_ = lambda i: x0 + i * (x1 - x0) / max(1, n - 1)
    py_ = lambda r: y0 + [p[0] for p in pess].index(r.get("pessoa")) * lh + lh / 2
    pts = [(px_(i), py_(r)) for i, r in enumerate(et)]
    for i, (x, y) in enumerate(pts):
        txt(s, x - 20, TOPO + 6, 40, 30, str(i + 1), 20, CIN, al=PP_ALIGN.CENTER, ml=0)
    poli(s, pts, LAR_F, 2.5, False, False)
    for x, y in pts: forma(s, MSO_SHAPE.OVAL, x - 11, y - 11, 22, 22, LAR_F)
    ye = pts[-1][1]
    seta(s, 1480, ye, 1540, ye, TXT, 2)
    retang(s, 1550, ye - 50, 306, 100, PRETO)
    txt(s, 1568, ye - 46, 270, 50, k.get("chegada", ""), 26, "FFFFFF", bold=True, ml=1)
    txt(s, 1568, ye + 2, 270, 40, k.get("chegada_texto", ""), 20, CIN_C, ml=1)
    if k.get("resumo"): txt(s, 1500, ye + 80, 356, 100, k["resumo"], 24, LAR_ESC, bold=True, ml=3)
    if k.get("nota"): txt(s, 64, 950, 1700, 34, k["nota"], 20, CIN, ital=True, ml=1)

def dg_organograma(s, sec):
    k = sec["kv"]; fl = sec["linhas"][:4]
    xc = 960; yt = TOPO + 20
    card(s, 64, yt, 430, 130, fundo="ECEAE5", borda="ECEAE5")
    txt(s, 84, yt + 14, 390, 28, (k.get("lateral_rotulo") or "").upper(), 20, CIN, bold=True, ml=1)
    txt(s, 84, yt + 48, 390, 36, k.get("lateral", ""), 26, TXT, bold=True, ml=1)
    txt(s, 84, yt + 88, 390, 30, k.get("lateral_detalhe", ""), 20, CIN, ml=1)
    seta(s, 494, yt + 65, 640, yt + 65, LAR_F, 2, False, False)
    retang(s, 640, yt, 640, 130, PRETO); retang(s, 640, yt, 640, 6, LAR_F)
    txt(s, 664, yt + 18, 590, 30, k.get("topo_rotulo", "").upper(), 20, LAR_L, bold=True, ml=1)
    txt(s, 664, yt + 56, 590, 70, k.get("topo", ""), 24, "FFFFFF", ml=2)
    if k.get("direita"):
        card(s, 1426, yt, 430, 130, fundo="FFFFFF", borda="8F8C85")
        txt(s, 1446, yt + 14, 390, 28, (k.get("direita_rotulo") or "").upper(), 20, CIN, bold=True, ml=1)
        txt(s, 1446, yt + 50, 390, 70, k["direita"], 22, TXT, ml=2)
        seta(s, 1280, yt + 65, 1426, yt + 65, CIN, 2, True, False)
    n = max(1, len(fl)); bw = 300; gap = 48
    tot = n * bw + (n - 1) * gap; xs0 = 640 + (640 - tot) / 2 if tot < 640 else 64
    xs0 = max(64, 960 - tot / 2)
    yf = yt + 330
    poli(s, [(960, yt + 130), (960, yt + 230)], TXT, 2, False, False)
    retang(s, xs0 + bw / 2, yt + 230, tot - bw, 2, TXT)
    for i, r in enumerate(fl):
        x = xs0 + i * (bw + gap)
        retang(s, x + bw / 2, yt + 230, 2, 100, TXT)
        card(s, x, yf, bw, 130, fundo="FFFFFF", borda="8F8C85")
        retang(s, x, yf + 10, 6, 110, LAR_F)
        txt(s, x + 26, yf + 14, bw - 40, 40, r.get("nome", ""), 24, TXT, bold=True, ml=1)
        txt(s, x + 26, yf + 56, bw - 40, 66, r.get("detalhe", ""), 20, CIN, ml=2)
    if k.get("numero"):
        txt(s, 1430, yf - 20, 200, 120, k["numero"], 110, LAR_F, bold=True, ml=0)
        txt(s, 1430, yf + 110, 420, 100, k.get("numero_texto", ""), 22, CIN, ml=3)

def dg_etapas(s, sec):
    k = sec["kv"]; et = sec["linhas"][:6]; n = max(1, len(et))
    cores = ["0E0E0E", "6B3410", "A84D0E", "E8650A", "F5BDA1", "FBE0D0"]
    bw = 1730 / n
    for i, r in enumerate(et):
        x = 64 + i * bw
        forma(s, MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.CHEVRON, x, TOPO + 20, bw - 8, 110, cores[i])
        txt(s, x + (36 if i == 0 else 70), TOPO + 20, 60, 110, str(i + 1), 52, "FFFFFF" if i < 4 else TXT, bold=True, anc=MSO_ANCHOR.MIDDLE, ml=0)
        txt(s, x + 10, TOPO + 160, bw - 40, 40, r.get("etapa", ""), 26, TXT, bold=True, ml=2)
        nl = est_linhas(r.get("descricao", ""), bw - 40, 21)
        txt(s, x + 10, TOPO + 214, bw - 40, nl * 28 + 4, r.get("descricao", ""), 21, CIN, ml=5)
        txt(s, x + 10, TOPO + 440, bw - 40, 30, r.get("reunioes", ""), 22, LAR_F, bold=True, ml=1)
    yl = TOPO + 530
    retang(s, 64, yl, 1730, 2, TXT)
    for it in sec["itens"][:4]:
        a, _, b = it.partition(" | ")
        if b.strip().isdigit() and 1 <= int(b) <= n:
            cx_ = 64 + (int(b) - 1) * bw + bw / 2
            forma(s, MSO_SHAPE.DIAMOND, cx_ - 14, yl - 13, 28, 28, LAR_F)
            txt(s, cx_ - bw / 2 + 10, yl + 26, bw - 20, 70, a, 21, TXT, bold=True, al=PP_ALIGN.CENTER, ml=2)
    if k.get("nota"): txt(s, 64, 930, 1730, 50, k["nota"], 21, CIN, ital=True, ml=2)

def dg_causas(s, sec):
    """Sintoma à esquerda; causas numeradas (i), (ii)... à direita, com a evidência de cada uma."""
    k = sec["kv"]; lin = sec["linhas"][:6]; n = max(1, len(lin))
    x0, xn, xc, xe = 64, 520, 600, 1150
    ycab = TOPO + 20
    txt(s, xc, ycab, 500, 28, "CAUSA PROVÁVEL", 20, CIN, bold=True, ml=0)
    txt(s, xe, ycab, 640, 28, "EVIDÊNCIA", 20, CIN, bold=True, ml=0)
    y0, y1 = ycab + 50, 985
    h = (y1 - y0) / n
    cy = [y0 + h * i + h / 2 for i in range(n)]
    ys = (cy[0] + cy[-1]) / 2
    retang(s, x0, ys - 100, 400, 200, PRETO)
    txt(s, x0 + 28, ys - 76, 344, 26, (k.get("rotulo_sintoma") or "SINTOMA").upper(), 20, LAR_L, bold=True, ml=0)
    txt(s, x0 + 28, ys - 40, 344, 130, k.get("sintoma", "PENDENTE"), 28, "FFFFFF", bold=True, ml=3)
    retang(s, x0 + 400, ys - 1, xn - 40 - (x0 + 400), 2, "8F8C85")
    retang(s, xn - 40, cy[0], 2, cy[-1] - cy[0] + 2, "8F8C85")
    rom = ["(i)", "(ii)", "(iii)", "(iv)", "(v)", "(vi)"]
    for i, r in enumerate(lin):
        retang(s, xn - 40, cy[i] - 1, 30, 2, "8F8C85")
        txt(s, xn - 6, cy[i] - 18, 90, 36, rom[i], 22, LAR_F, ital=True, bold=True, ml=0)
        txt(s, xc, cy[i] - h / 2 + 10, 520, h - 20, r.get("causa", ""), 26, TXT, bold=True, anc=MSO_ANCHOR.MIDDLE, ml=2)
        txt(s, xe, cy[i] - h / 2 + 10, 700, h - 20, r.get("evidencia", ""), 21, SEC, anc=MSO_ANCHOR.MIDDLE, ml=3)
        if i < n - 1: retang(s, xc, y0 + h * (i + 1), 1250, 1, "D9D6D0")

DIAGRAMAS = {"fluxo": dg_fluxo, "antes_depois": dg_antes_depois, "barras": dg_barras, "blocos": dg_blocos,
             "caminho": dg_caminho, "organograma": dg_organograma, "etapas": dg_etapas, "causas": dg_causas}

def diagrama(d, S, sec):
    k = sec["kv"]; tp = (k.get("tipo") or "").strip().lower()
    if tp not in DIAGRAMAS:
        AV.append(f"{sec['nome']}: tipo '{tp}' desconhecido; use {', '.join(DIAGRAMAS)}")
        return False
    s = d.slide(notas=notas(sec))
    moldura(d, s, tit(sec, "Diagrama"), fonte(S, sec), sub(sec))
    DIAGRAMAS[tp](s, sec)
    return True

def main(md, saida):
    T, S = parse(open(md, encoding="utf-8").read())
    if pendente(S.get("problem_statement", {}).get("kv", {}).get("impacto")):
        sys.exit("BLOQUEIO: impacto da dor ausente ou pendente. Pergunte ao consultor antes de gerar.")
    if pendente(S.get("problem_statement", {}).get("kv", {}).get("statement")):
        sys.exit("BLOQUEIO: Problem Statement ausente ou pendente. Pergunte ao consultor antes de gerar.")
    injetar_notas(S)
    d = Deck()
    capa(d, S, T); resumo(d, S)
    if S.get("voz_do_cliente", {}).get("itens"): voz(d, S)
    if S.get("custo_da_dor", {}).get("linhas"): custo(d, S)
    if "por_que_agora" in S and not pendente(S["por_que_agora"]["kv"].get("gancho")): agora(d, S)
    problem(d, S)
    for chave in [c for c in S if c.startswith("diagrama")]:
        diagrama(d, S, S[chave])
    abordagem(d, S)
    if S.get("ferramentas_da_trilha", {}).get("linhas"): ferramentas(d, S)
    cronograma(d, S); entregaveis(d, S); retorno(d, S)
    if "case" in S and not pendente(S["case"]["kv"].get("problema")): case(d, S)
    investimento(d, S); fora(d, S); proximos(d, S)
    if d.n > 13: AV.append(f"{d.n} slides: o teto é 13; corte opcionais")
    d.p.save(saida)
    print(f"gerado: {saida} ({d.n} slides, {d.n - 1} sem a capa)")
    if PDF:
        import subprocess
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", os.path.dirname(os.path.abspath(saida)), saida], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("PDF:", os.path.splitext(saida)[0] + ".pdf")
    for a in dict.fromkeys(AV): print("AVISO:", a)

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--pdf"]
    PDF = "--pdf" in sys.argv
    if len(args) != 2: sys.exit("uso: gerar_pptx.py estrutura.md saida.pptx [--pdf]  (PDF só se o usuário pedir)")
    main(*args)
