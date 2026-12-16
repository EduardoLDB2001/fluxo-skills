"""Parser do md de estrutura da proposta PRO. Sem dependências."""
import re, unicodedata

def slug(s):
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")

def parse(text):
    """Retorna (titulo, secoes). secoes: slug -> {nome, kv, itens, linhas}."""
    titulo, secoes, atual = "", {}, None
    cab = None
    for raw in text.splitlines():
        ln = raw.rstrip()
        if ln.startswith("# ") and not titulo:
            titulo = ln[2:].strip()
        elif ln.startswith("## "):
            nome = ln[3:].strip()
            atual = secoes.setdefault(slug(nome), {"nome": nome, "kv": {}, "itens": [], "linhas": []})
            cab = None
        elif atual is None:
            continue
        elif ln.lstrip().startswith("|"):
            cels = [c.strip() for c in ln.strip().strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cels if c):
                continue
            if cab is None:
                cab = [slug(c) for c in cels]
            else:
                atual["linhas"].append(dict(zip(cab, cels)))
        elif re.match(r"^\s*[-*] ", ln):
            corpo = re.sub(r"^\s*[-*] ", "", ln).strip()
            m = re.match(r"^([a-z][a-z0-9_]*):\s*(.*)$", corpo)
            if m:
                atual["kv"][m.group(1)] = m.group(2).strip()
            else:
                atual["itens"].append(corpo)
    return titulo, secoes

def pendente(v):
    return v is None or str(v).strip() == "" or str(v).strip().upper().startswith("PENDENTE")
