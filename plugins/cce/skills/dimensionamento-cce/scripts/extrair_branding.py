"""Extrai uma referência de branding (cores e fonte) de um site salvo, de um CSS ou de um PDF.

Uso:
    python extrair_branding.py referencia.html|.css|.pdf [--nome "Cliente"] > branding.json
    python extrair_branding.py https://site-do-cliente.com.br [--nome "Cliente"]   # só se a rede deste ambiente permitir

Saída (JSON): nome, cor_primaria, cor_secundaria, fonte, cores_candidatas, fontes_candidatas, fonte_da_referencia,
confianca ("media" ou "baixa": é uma leitura automática, o gerente confere com o cliente) e avisos.
Quando não consegue ler a referência (site bloqueado, PDF sem imagem, sem cores), diz isso nos avisos e NÃO inventa
cores: o protótipo cai para a paleta neutra e a skill pede ao gerente a referência de outro jeito.
"""

import argparse
import colorsys
import collections
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request

HEX = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
RGB = re.compile(r"rgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})")
VAR = re.compile(r"--([\w-]*(?:primary|primaria|brand|marca|accent|secondary|secundaria|main)[\w-]*)\s*:\s*([^;}{]+)", re.I)
FONTE = re.compile(r"font-family\s*:\s*([^;}{]+)", re.I)
GENERICAS = {"serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui", "inherit", "initial", "ui-sans-serif",
             "-apple-system", "blinkmacsystemfont", "segoe ui", "roboto", "helvetica", "helvetica neue", "arial", "emoji", "ui-serif"}


def para_hex(c):
    c = c.strip()
    m = HEX.search(c)
    if m:
        h = m.group(1)
        return "#" + (h if len(h) == 6 else "".join(x * 2 for x in h)).lower()
    m = RGB.search(c)
    if m:
        return "#%02x%02x%02x" % tuple(min(255, int(x)) for x in m.groups())
    return None


def saturacao(h):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    _, l, s = colorsys.rgb_to_hls(r, g, b)
    return s, l


def util(h):
    s, l = saturacao(h)
    return s > 0.25 and 0.12 < l < 0.88   # fora cinzas, quase-branco e quase-preto


def ler(ref):
    if re.match(r"^https?://", ref):
        req = urllib.request.Request(ref, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            html = r.read().decode("utf8", "replace")
        extra = ""
        for href in re.findall(r'<link[^>]+rel=["\']stylesheet["\'][^>]*href=["\']([^"\']+)', html, re.I)[:4]:
            try:
                url = urllib.request.urljoin(ref, href)
                extra += urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=15).read().decode("utf8", "replace")
            except Exception:
                pass
        return html + "\n" + extra, "site"
    ext = os.path.splitext(ref)[1].lower()
    if ext == ".pdf":
        return pdf_para_cores(ref), "pdf"
    return open(ref, encoding="utf8", errors="replace").read(), "arquivo"


def pdf_para_cores(caminho):
    """Lê o PDF: 1) códigos hex escritos no texto (manual de marca), com papel primária/secundária quando indicado;
    2) cores dominantes das páginas renderizadas, como reserva."""
    saida = ""
    try:
        txt = subprocess.run(["pdftotext", "-layout", caminho, "-"], capture_output=True, text=True, timeout=60).stdout
    except Exception:
        txt = ""
    for m in re.finditer(r"#([0-9a-fA-F]{6})\b", txt):
        antes = txt[max(0, m.start() - 70):m.start()].lower()
        if re.search(r"prim[aá]ri", antes):
            saida += f" --brand-primary:#{m.group(1)}; "
        elif re.search(r"secund[aá]ri", antes):
            saida += f" --brand-secondary:#{m.group(1)}; "
        else:
            saida += f" #{m.group(1)} "
    try:
        from PIL import Image
    except Exception:
        return saida
    tmp = tempfile.mkdtemp()
    try:
        subprocess.run(["pdftoppm", "-r", "40", "-f", "1", "-l", "3", "-png", caminho, os.path.join(tmp, "p")], check=True, timeout=60)
    except Exception:
        return saida
    cont = collections.Counter()
    for f in sorted(os.listdir(tmp)):
        im = Image.open(os.path.join(tmp, f)).convert("RGB").resize((80, 80))
        dados = im.tobytes()
        for i in range(0, len(dados), 3):
            q = tuple((c // 16) * 16 + 8 for c in dados[i:i + 3])
            cont["#%02x%02x%02x" % q] += 1
    return saida + " " + " ".join(h for h, n in cont.most_common(400) for _ in range(min(n, 30)))


def extrair(ref, nome):
    avisos = []
    try:
        texto, tipo = ler(ref)
    except Exception as e:
        return {"nome": nome, "cor_primaria": None, "cor_secundaria": None, "fonte": None, "cores_candidatas": [], "fontes_candidatas": [],
                "fonte_da_referencia": ref, "confianca": "baixa",
                "avisos": [f"Não consegui ler a referência ({type(e).__name__}). Abrir o site pelo navegador/WebFetch da skill, salvar o HTML ou pedir o PDF ao gerente."]}
    if not texto.strip():
        avisos.append("A referência não trouxe texto nem imagem legível (PDF sem poppler/Pillow ou vazio).")
    prior = collections.OrderedDict()
    m = re.search(r'<meta[^>]+name=["\']theme-color["\'][^>]*content=["\']([^"\']+)', texto, re.I)
    if m and para_hex(m.group(1)):
        prior[para_hex(m.group(1))] = 100
    for nome_var, val in VAR.findall(texto):
        h = para_hex(val)
        if h and util(h):
            prior[h] = prior.get(h, 0) + 40 + (30 if re.search(r"primary|primaria", nome_var, re.I) else 25 if re.search(r"secondary|secundaria", nome_var, re.I) else 10 if re.search(r"brand|marca", nome_var, re.I) else 0)
    cont = collections.Counter()
    for c in HEX.findall(texto) + [None] * 0:
        h = para_hex("#" + c)
        if h and util(h):
            cont[h] += 1
    for m in RGB.finditer(texto):
        h = para_hex(m.group(0))
        if h and util(h):
            cont[h] += 1
    pont = collections.Counter(cont)
    for h, v in prior.items():
        pont[h] += v
    cores = [h for h, _ in pont.most_common(8)]
    fontes = []
    for val in FONTE.findall(texto):
        for f in val.split(","):
            f = f.strip().strip("'\"")
            if f and f.lower() not in GENERICAS and not f.startswith("var(") and f not in fontes:
                fontes.append(f)
    if not cores:
        avisos.append("Nenhuma cor de marca encontrada (só cinzas, preto e branco). Pedir ao gerente as cores ou um PDF de identidade visual.")
    if not fontes and tipo != "pdf":
        avisos.append("Nenhuma fonte própria encontrada: o protótipo usa a fonte do sistema.")
    if tipo == "pdf":
        avisos.append("Cores lidas do texto do PDF (códigos hex) e das páginas renderizadas: conferir com o cliente. Fonte não é extraída de PDF.")
    return {"nome": nome, "cor_primaria": cores[0] if cores else None, "cor_secundaria": cores[1] if len(cores) > 1 else None,
            "fonte": fontes[0] if fontes else None, "cores_candidatas": cores, "fontes_candidatas": fontes[:5],
            "fonte_da_referencia": ref, "confianca": "media" if cores else "baixa", "avisos": avisos}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("referencia")
    ap.add_argument("--nome", default="")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(extrair(a.referencia, a.nome), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
