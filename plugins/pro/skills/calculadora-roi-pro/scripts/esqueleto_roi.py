#!/usr/bin/env python3
"""Monta o esqueleto do JSON da calculadora de ROI a partir da entrada do dimensionamento-pro (o mesmo entrada.json que a skill
dimensionamento-pro usou), para que premissas, falas, evento crítico, nomes das opções e entregáveis venham do contexto do cliente
e não de modelo genérico. Não inventa número: premissas sem valor numérico ficam sem valor e viram pendência; linhas de custo e
efeitos das opções são preenchidos depois, com o cliente.

Uso: python3 esqueleto_roi.py entrada_dimensionamento.json roi.json
"""
import json, re, sys, unicodedata


def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", t).strip("_")[:32] or "premissa"


def numero(v):
    if isinstance(v, (int, float)):
        return v
    m = re.search(r"-?\d+(?:[.\d]*\d)?(?:,\d+)?", str(v or ""))
    if not m:
        return None
    s = m.group(0)
    s = s.replace(".", "").replace(",", ".") if "," in s else s
    try:
        return float(s)
    except ValueError:
        return None


def fonte(t):
    t = (t or "").lower()
    return "cliente" if "client" in t else "benchmark" if "bench" in t else "estimativa"


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    e = json.load(open(sys.argv[1], encoding="utf-8"))
    cliente = e["cliente"]
    premissas, pendentes, usados = [], [], set()
    for p in e.get("premissas_roi") or []:
        pid = slug(p.get("premissa", ""))
        while pid in usados: pid += "_2"
        usados.add(pid)
        val = numero(p.get("valor"))
        item = {"id": pid, "rotulo": p.get("premissa", ""), "valor": val, "unidade": p.get("unidade", ""), "fonte": fonte(p.get("fonte"))}
        if val is None:
            pendentes.append(f"premissa '{item['rotulo']}': sem valor numérico ({p.get('valor')!r})")
        if "%" in str(p.get("valor", "")) and not item["unidade"]:
            item["unidade"] = "%"
        premissas.append(item)
    ent = e.get("entregaveis") or []
    expl = next((x["entregavel"] for x in ent if x.get("fase") == "Exploração"), "")
    art = (e.get("artefato_de_uso") or {}).get("nome", "")
    pq = e.get("por_que_agora") or {}
    evento = re.sub(r"\*\*", "", pq.get("titulo") or "")
    ps = (e.get("problem_statement") or {})
    out = {
        "cliente": cliente,
        "evento_critico": evento,
        "premissas": premissas,
        "linhas": [],
        "opcoes": [
            {"nome": "Exploração", "indireto": True, "descricao": expl},
            {"nome": "Exploração + Construção", "descricao": art, "efeitos": []},
            {"nome": "Exploração + Construção + Resolução", "herda": "Exploração + Construção", "descricao": "Indicador medido na Resolução", "efeitos": []},
        ],
        "falas": e.get("falas") or [],
        "_contexto_para_preencher": {
            "quanto_custa_hoje": (ps.get("quanto_custa_hoje") or {}).get("texto"),
            "indicadores": e.get("indicadores") or [],
            "linguajar_do_cliente": e.get("linguajar") or [],
            "fluxos": [f.get("nome") for f in e.get("fluxos", [])],
            "trilha": (e.get("trilha") or {}).get("valor"),
        },
    }
    json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"gerado: {sys.argv[2]} ({len(premissas)} premissas, {len(out['falas'])} falas)")
    print("Falta preencher, com o cliente e com o mesmo linguajar dele:")
    print(" - linhas: a conta aberta do custo da dor (de 'quanto_custa_hoje'), cada fator ligado a uma premissa")
    print(" - efeitos de cada opção: quais premissas mudam, para quanto (a meta do indicador, quando houver), a fonte e o motivo")
    for x in pendentes: print(" - " + x)
    if not premissas: print(" - o dimensionamento não trouxe `premissas_roi`: levantar as premissas com o cliente")
    print(" - remover a chave _contexto_para_preencher quando terminar (o gerador a ignora)")


if __name__ == "__main__":
    main()
