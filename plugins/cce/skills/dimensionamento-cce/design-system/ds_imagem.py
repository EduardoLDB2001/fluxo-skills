"""Imagens dos protótipos.

Ordem de prioridade (a mesma que a skill manda seguir):
1. `src` do cliente: arquivo local (embutido no HTML) ou URL.
2. Foto fictícia online por palavra-chave (`busca`, em inglês), só com `--fotos-online`; se falhar, cai no item 3.
3. Ilustração fictícia gerada a partir do contexto (`tema`): funciona offline e usa as variáveis de marca.
Nunca deixar bloco de imagem vazio nem usar caixa cinza com ícone no lugar da imagem.
"""
import base64
import mimetypes
import os
import re

E = lambda s: (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))

FOTOS_ONLINE = True  # foto da web por palavra-chave em inglês; a ilustração fica por baixo e cobre se não carregar
PASTA_BASE = "."


BUSCA_EN = [
    (("carro", "veículo", "veiculo", "oficina", "mecânic", "mecanic", "pneu", "motor", "revisão", "revisao", "auto"), "car,mechanic,garage"),
    (("peça", "peca", "freio", "óleo", "oleo", "bateria"), "car,parts"),
    (("bolo", "torta", "doce", "confeit", "cupcake"), "cake,dessert"), (("pão", "pao", "padaria", "fermenta"), "bread,bakery"),
    (("coxinha", "salgad", "empada", "pastel"), "snacks,brazilian"), (("café", "cafe", "bebida", "suco"), "coffee,cafe"),
    (("prato", "marmita", "refeição", "refeicao", "almoço", "almoco", "comida", "cardápio", "cardapio", "salada"), "food,meal"),
    (("clínica", "clinica", "paciente", "consulta", "saúde", "saude"), "clinic,doctor"), (("academia", "treino", "aluno"), "gym,fitness"),
    (("imóvel", "imovel", "apartamento", "casa", "obra", "reforma"), "house,interior"), (("loja", "unidade", "fachada", "balcão", "balcao"), "storefront,shop"),
    (("entrega", "pedido", "encomenda", "embalagem", "estoque"), "delivery,package"), (("escola", "aula", "professor"), "classroom,school"),
    (("salão", "salao", "beleza", "cabelo"), "salon,hair"), (("cliente", "atendente", "equipe", "pessoa"), "customer,service,portrait"),
]


def busca_auto(texto):
    t = str(texto).lower()
    for palavras, kw in BUSCA_EN:
        if any(x in t for x in palavras):
            return kw
    return ""


def _h(s):
    n = 0
    for ch in str(s):
        n = (n * 131 + ord(ch)) % 1000003
    return n


CATEGORIAS = [
    ("cake", ("bolo", "torta", "doce", "brigadeiro", "sobremesa", "cupcake", "confeit")),
    ("loaf", ("pão", "pao", "padaria", "baguete", "focaccia", "fermenta", "integral")),
    ("coxinha", ("coxinha", "salgad", "empada", "pastel", "cento", "festa")),
    ("cup", ("café", "cafe", "chá", "cha ", "suco", "bebida", "drink", "cerveja", "vinho", "capuccino")),
    ("prato", ("prato", "marmita", "refeição", "refeicao", "almoço", "almoco", "lanche", "pizza", "hambúrguer", "hamburguer", "comida", "cardápio", "cardapio", "fruta", "salada")),
    ("pessoa", ("cliente", "atendente", "pessoa", "retrato", "equipe", "aluno", "professor", "paciente", "perfil", "dona", "dono", "cozinheir", "entregador", "motorista")),
    ("loja", ("loja", "unidade", "fachada", "escritório", "escritorio", "academia", "clínica", "clinica", "salão", "salao", "padaria ", "balcão", "balcao")),
    ("casa", ("imóvel", "imovel", "apartamento", "casa", "obra", "condomínio", "condominio", "reforma")),
    ("caixa", ("produto", "caixa", "pedido", "entrega", "kit", "embalagem", "pacote", "encomenda", "estoque")),
]


def categoria(texto):
    t = str(texto).lower() + " "
    for nome, pals in CATEGORIAS:
        if any(p in t for p in pals):
            return nome
    return "abstrato"


# Cenas em viewBox 160x100. Só variáveis de marca (--b100..--b800), nada de cor fixa.
CENAS = {
    "cake": ('<ellipse cx="80" cy="84" rx="52" ry="7" fill="var(--b300)"/><rect x="44" y="46" width="72" height="36" rx="5" fill="var(--b400)"/>'
             '<path d="M44 52h72v6c-6 0-6 10-12 10s-6-8-12-8-6 8-12 8-6-10-12-10-6 8-12 8-6-6-12-6z" fill="var(--b100)"/>'
             '<rect x="44" y="46" width="72" height="8" rx="4" fill="var(--b200)"/><circle cx="80" cy="40" r="5" fill="var(--b700)"/>'
             '<rect x="79" y="30" width="2" height="8" rx="1" fill="var(--b600)"/>'),
    "loaf": ('<ellipse cx="80" cy="82" rx="56" ry="6" fill="var(--b300)"/><path d="M26 74c-4-24 20-40 54-40s58 16 54 40c0 6-6 8-12 8H38c-6 0-12-2-12-8z" fill="var(--b400)"/>'
             '<path d="M58 44l10 18M80 40l10 22M102 44l10 18" stroke="var(--b100)" stroke-width="4" stroke-linecap="round"/>'
             '<path d="M30 72h100" stroke="var(--b600)" stroke-width="2" opacity=".35"/>'),
    "coxinha": ('<ellipse cx="80" cy="86" rx="48" ry="5" fill="var(--b300)"/><path d="M80 18c20 16 30 36 22 54-4 8-14 12-22 12s-18-4-22-12c-8-18 2-38 22-54z" fill="var(--b400)"/>'
                '<path d="M66 40c4-8 10-12 14-14M64 60c2 6 6 10 12 12" stroke="var(--b200)" stroke-width="4" stroke-linecap="round" fill="none"/>'
                '<ellipse cx="80" cy="82" rx="10" ry="4" fill="var(--b700)" opacity=".5"/>'),
    "cup": ('<ellipse cx="80" cy="86" rx="44" ry="6" fill="var(--b300)"/><path d="M52 40h48v26c0 10-8 18-24 18s-24-8-24-18z" fill="var(--b100)"/>'
            '<path d="M100 48h8c8 0 8 16 0 16h-8" stroke="var(--b100)" stroke-width="5" fill="none"/><ellipse cx="76" cy="40" rx="24" ry="5" fill="var(--b700)"/>'
            '<path d="M66 26c-4-6 4-8 0-14M80 28c-4-6 4-8 0-14M92 26c-4-6 4-8 0-14" stroke="var(--b300)" stroke-width="3" stroke-linecap="round" fill="none"/>'),
    "prato": ('<circle cx="80" cy="54" r="40" fill="var(--b100)"/><circle cx="80" cy="54" r="30" fill="var(--b50)"/>'
              '<circle cx="68" cy="50" r="11" fill="var(--b400)"/><circle cx="92" cy="46" r="9" fill="var(--b300)"/><circle cx="84" cy="66" r="10" fill="var(--b600)"/>'
              '<path d="M24 28v26M30 28v26M36 28v26M24 54h12v18" stroke="var(--b300)" stroke-width="2.5" fill="none" stroke-linecap="round"/>'),
    "pessoa": ('<circle cx="80" cy="40" r="17" fill="var(--b300)"/><path d="M42 98c0-24 16-36 38-36s38 12 38 36z" fill="var(--b500)"/>'
               '<path d="M63 38c0-14 8-20 18-20s17 6 17 18c-6-4-12-8-18-8s-12 4-17 10z" fill="var(--b800)"/>'),
    "loja": ('<rect x="34" y="42" width="92" height="44" fill="var(--b100)"/><path d="M28 24h104l6 20H22z" fill="var(--b500)"/>'
             '<path d="M44 24l-4 20M62 24l-2 20M80 24v20M98 24l2 20M116 24l4 20" stroke="var(--b100)" stroke-width="6" opacity=".55"/>'
             '<rect x="70" y="56" width="22" height="30" fill="var(--b700)"/><rect x="42" y="54" width="20" height="18" fill="var(--b300)"/><rect x="100" y="54" width="18" height="18" fill="var(--b300)"/>'),
    "casa": ('<rect x="40" y="48" width="80" height="40" fill="var(--b100)"/><path d="M30 50l50-34 50 34z" fill="var(--b600)"/>'
             '<rect x="70" y="62" width="20" height="26" fill="var(--b500)"/><rect x="48" y="58" width="14" height="14" fill="var(--b300)"/><rect x="98" y="58" width="14" height="14" fill="var(--b300)"/>'
             '<rect x="104" y="24" width="8" height="16" fill="var(--b700)"/>'),
    "caixa": ('<path d="M34 38l46-18 46 18v44l-46 18-46-18z" fill="var(--b300)"/><path d="M34 38l46 18 46-18M80 56v44" stroke="var(--b600)" stroke-width="2.5" fill="none"/>'
              '<path d="M80 56l46-18v44l-46 18z" fill="var(--b500)"/><path d="M62 30l46 18v14L62 44z" fill="var(--b100)" opacity=".9"/>'),
    "abstrato": ('<circle cx="58" cy="54" r="30" fill="var(--b300)"/><rect x="74" y="30" width="56" height="52" rx="8" fill="var(--b500)"/>'
                 '<path d="M30 92h100" stroke="var(--b600)" stroke-width="3" stroke-linecap="round"/>'),
}


def ilustracao(tema, chave=""):
    cat = categoria(tema)
    giro = (_h(chave or tema) % 9 - 4) * 5
    return (f'<svg class="ilu" viewBox="0 0 160 100" preserveAspectRatio="xMidYMid slice" role="img" aria-label="Imagem ilustrativa: {E(tema)}" '
            f'style="filter:hue-rotate({giro}deg)"><rect width="160" height="100" fill="var(--b50)"/>'
            f'<circle cx="132" cy="20" r="26" fill="var(--b100)"/><rect y="84" width="160" height="16" fill="var(--b100)"/>{CENAS[cat]}</svg>')


def _embutir(src):
    if re.match(r"^(https?:|data:)", src):
        return src
    for caminho in (src, os.path.join(PASTA_BASE, src)):
        if os.path.isfile(caminho):
            tipo = mimetypes.guess_type(caminho)[0] or "image/png"
            with open(caminho, "rb") as f:
                return f"data:{tipo};base64,{base64.b64encode(f.read()).decode()}"
    return None


def _com_reserva(ilu, url, alt, cls):
    """Ilustração por baixo; a foto cobre quando carrega e some se falhar (offline ou URL quebrada)."""
    return (f'<div class="{cls}">{ilu}<img src="{E(url)}" alt="{E(alt)}" loading="lazy" '
            f'onload="this.previousElementSibling.style.display=\'none\'" onerror="this.remove()"></div>')


def foto(spec, titulo="", cls="foto"):
    """spec: None | str (tema) | dict {src, tema, busca, alt}. Sempre devolve algo com imagem."""
    if isinstance(spec, str):
        spec = {"tema": spec}
    spec = spec or {}
    tema = spec.get("tema") or titulo
    alt = spec.get("alt") or tema
    ilu = ilustracao(tema, titulo)
    src = _embutir(str(spec["src"])) if spec.get("src") else None
    if src and not src.startswith("http"):
        return f'<div class="{cls}"><img src="{E(src)}" alt="{E(alt)}" loading="lazy"></div>'
    if src:
        return _com_reserva(ilu, src, alt, cls)
    busca = spec.get("busca") or (busca_auto(f"{tema} {titulo}") if FOTOS_ONLINE else "")
    if FOTOS_ONLINE and busca:
        kw = re.sub(r"[^a-z0-9,]", "", str(busca).lower().replace(" ", ","))
        url = f"https://loremflickr.com/640/480/{kw}?lock={_h(titulo or tema) % 900 + 1}"
        return _com_reserva(ilu, url, alt, cls)
    return f'<div class="{cls}">{ilu}</div>'


def real(spec):
    """True quando a imagem é foto (do cliente ou online). Ilustração não vai de fundo de herói: fica sem graça."""
    if isinstance(spec, dict):
        return bool(spec.get("src") or (FOTOS_ONLINE and (spec.get("busca") or busca_auto(f"{spec.get('tema', '')}"))))
    return False
