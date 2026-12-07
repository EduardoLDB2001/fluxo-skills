"""Tokens do design system: transforma o branding do cliente em variáveis CSS (escala da marca, neutros com a matiz da marca,
raio, fonte, tema claro e escuro). Nenhuma cor de marca fica fixa no CSS."""
import colorsys
import re

COR = re.compile(r"^#[0-9a-fA-F]{6}$")
PADRAO = "#3B5BDB"  # só quando não há branding; o protótipo avisa


def _rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


def _hex(r, g, b):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v * 255))) for v in (r, g, b))


def mistura(a, b, t):
    ra, rb = _rgb(a), _rgb(b)
    return _hex(*[x + (y - x) * t for x, y in zip(ra, rb)])


def luminancia(h):
    f = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = map(f, _rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def sobre(h):
    """Texto sobre a cor da marca: branco ou quase preto, o que tiver mais contraste."""
    return "#ffffff" if luminancia(h) < 0.4 else "#14161c"


def hsl(h):
    r, g, b = _rgb(h)
    hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
    return hh * 360, ss, ll


def _hsl(h, s, l):
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360, l, s)
    return _hex(r, g, b)


def escala(c):
    """Escala 50..900 a partir da cor da marca (500 = a própria cor)."""
    br, pr = "#ffffff", "#000000"
    return {50: mistura(c, br, .93), 100: mistura(c, br, .85), 200: mistura(c, br, .7), 300: mistura(c, br, .5), 400: mistura(c, br, .25),
            500: c, 600: mistura(c, pr, .13), 700: mistura(c, pr, .3), 800: mistura(c, pr, .48), 900: mistura(c, pr, .64)}


def neutros(matiz, tema):
    h = matiz
    if tema == "escuro":
        return dict(bg=_hsl(h, .14, .055), surf=_hsl(h, .12, .09), surf2=_hsl(h, .11, .125), bd=_hsl(h, .10, .17), bd2=_hsl(h, .09, .25),
                    tx=_hsl(h, .10, .96), tx2=_hsl(h, .08, .72), tx3=_hsl(h, .07, .52), sombra="none")
    return dict(bg=_hsl(h, .16, .972), surf="#ffffff", surf2=_hsl(h, .14, .962), bd=_hsl(h, .12, .91), bd2=_hsl(h, .10, .84),
                tx=_hsl(h, .22, .10), tx2=_hsl(h, .09, .36), tx3=_hsl(h, .06, .55), sombra="0 1px 2px #1018280a")


RAIOS = {"reto": (6, 10), "suave": (10, 16), "redondo": (14, 22)}


def bloco_css(brand):
    """Devolve o CSS de variáveis: :root (claro) e [data-tema=escuro]."""
    cor = brand.get("cor_primaria") if COR.match(str(brand.get("cor_primaria", ""))) else PADRAO
    sec = brand.get("cor_secundaria") if COR.match(str(brand.get("cor_secundaria", ""))) else mistura(cor, "#ffffff", .35)
    matiz = hsl(cor)[0]
    r, rl = RAIOS.get(str(brand.get("raio", "suave")), RAIOS["suave"])
    fonte = re.sub(r"[^\w ,'-]", "", str(brand.get("fonte") or "")).strip()
    pilha = (f'"{fonte}",' if fonte else "") + 'Inter,"SF Pro Text",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif'
    sc = escala(cor)
    # no escuro, marca muito escura perde contraste: usa um tom mais claro como 500
    cor_esc = cor if luminancia(cor) > .12 else next((sc[k] for k in (400, 300, 200) if luminancia(sc[k]) > .12), sc[200])
    sce = escala(cor_esc)

    def marca(e, on):
        return "".join(f"--b{k}:{v};" for k, v in e.items()) + f"--on-b:{on};--acento:{sec};--on-acento:{sobre(sec)};"
    comum = (f"--fonte:{pilha};--mono:'JetBrains Mono','SF Mono',ui-monospace,Menlo,Consolas,monospace;--r:{r}px;--rl:{rl}px;"
             "--ok:#16a34a;--av:#d97706;--er:#dc2626;")

    def neu(t):
        n = neutros(matiz, t)
        return "".join(f"--{k}:{v};" for k, v in n.items())
    return (f":root,[data-tema=claro]{{{comum}{marca(sc, sobre(cor))}{neu('claro')}}}\n"
            f"[data-tema=escuro]{{{marca(sce, sobre(cor_esc))}{neu('escuro')}--ok:#4ade80;--av:#fbbf24;--er:#f87171;}}\n")
