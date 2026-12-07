"""Revisor automático do protótipo: abre o HTML num navegador e CLICA EM TUDO antes de entregar.

Pega o que o olho não pega: erro de JavaScript (ex.: "Cannot read properties of null"), botão que não leva a lugar nenhum, tela sem voltar,
sino sem destino, gráfico que não reage ao filtro, toggle com on e off parecidos no modo escuro, rolagem horizontal no celular.
Uso: python revisar_prototipo.py arquivo.html   (sai com código 1 se houver erro). Sem navegador instalado, roda só a checagem estática e avisa.
"""
import json
import re
import sys

CLICAVEL = ("button, .btn, [data-go], [data-sheet], .atalho, .item:has(.seta), .add, .ib, .kpi[data-go], .seg button, tr[data-go], "
            ".opcao button, .heroi .acoes-h button, .grade [data-go], a[data-t]")


def estatico(htm):
    erros, avisos = [], []
    telas = set(re.findall(r'<section class="tela" id="([^"]+)"', htm))
    corpo = re.sub(r"<script.*?</script>|<style.*?</style>", "", htm, flags=re.S)
    for alvo in sorted(set(re.findall(r'data-go="([^"]*)"', corpo))):
        if alvo not in telas:
            erros.append(f"data-go aponta para tela que não existe: '{alvo}'")
    templates = dict(re.findall(r'<template id="sh-([^"]+)">(.*?)</template>', corpo, flags=re.S))
    for sh in sorted(set(re.findall(r'data-sheet="([^"]*)"', corpo))):
        if sh not in templates:
            erros.append(f"data-sheet sem folha: '{sh}'")
        elif 'class="sheet"' not in templates[sh]:
            erros.append(f"folha '{sh}' vazia")
    for tid in sorted(telas):
        sec = re.search(rf'<section class="tela" id="{re.escape(tid)}".*?</section>', corpo, flags=re.S)
        if sec and 'voltar' not in sec.group(0):
            erros.append(f"tela '{tid}' sem botão de voltar")
    for sino in re.findall(r'<(?:button|div)[^>]*aria-label="Notificações"[^>]*>', corpo):
        if "data-go" not in sino:
            erros.append("sino sem destino (data-go)")
    for lixo in ("undefined", "NaN", "None", "[object Object]", "__NOTAS__", "__MENU__", "__TELAS__", "__INI__"):
        if lixo in re.sub(r"<[^>]+>", " ", corpo) or lixo in ("__NOTAS__", "__MENU__", "__TELAS__", "__INI__") and lixo in htm:
            erros.append(f"texto quebrado no HTML: '{lixo}'")
    return erros, avisos


def _estado(page):
    return page.evaluate("""()=>({a:atual,v:$('#veu').classList.contains('on'),t:getComputedStyle($('#toast')).display!=='none',
        g:document.body.classList.contains('guia-on'),h:($('.tela:not([hidden])')||{}).innerHTML?.length||0,
        x:[...document.querySelectorAll('.tela:not([hidden]) [data-var]>:not([hidden])')].map(e=>e.dataset.v).join('|')})""")


def dinamico(caminho):
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        return None, ["navegador (playwright) indisponível: só a checagem estática foi feita; no chat, NÃO dizer que o protótipo foi testado clicando"], 0
    erros, avisos, cliques = [], [], 0
    with sync_playwright() as pw:
        nav = pw.chromium.launch()
        for modo, larg, alt in (("painel", 1366, 820), ("app", 390, 844)):
            ctx = nav.new_context(viewport={"width": larg, "height": alt})
            page = ctx.new_page()
            logs = []
            page.on("pageerror", lambda e, l=logs: l.append(f"erro de JavaScript: {str(e)[:160]}"))
            page.on("console", lambda m, l=logs: l.append(f"console.error: {m.text[:160]}") if m.type == "error" and "Failed to load resource" not in m.text else None)
            page.goto("file://" + caminho)
            page.add_style_tag(content="*{transition:none!important;animation:none!important}")
            page.wait_for_timeout(250)
            perfis = page.evaluate("[...document.querySelectorAll('[data-perfil]')].map(b=>b.dataset.perfil)")
            for perfil in perfis:
                page.evaluate("p=>{sair&&0;document.querySelector('[data-perfil=\"'+p+'\"]').click()}", perfil)
                if not page.evaluate("INI[perfil]&&INI[perfil]['%s']" % modo):
                    page.evaluate("sair()")
                    continue
                page.evaluate("m=>{ir(INI[perfil][m])}", modo)
                ids = page.evaluate("(m)=>{const ids=new Set();(MENU[perfil][m]||[]).forEach(x=>ids.add(x[0]));return Object.keys(TELAS).filter(k=>TELAS[k].plat===m)}", modo)
                for tid in ids:
                    alvo_modo = page.evaluate("TELAS['%s'].plat" % tid)
                    if alvo_modo != modo:
                        continue
                    page.evaluate("id=>{$('#veu').classList.remove('on');ir(id)}", tid)
                    rot = f"[{perfil}/{modo}/{tid}]"
                    if not page.evaluate("!!document.querySelector('.tela:not([hidden]) .voltar')"):
                        erros.append(f"{rot} sem botão de voltar")
                    if modo == "app" and page.evaluate("document.documentElement.scrollWidth>innerWidth+2"):
                        erros.append(f"{rot} rolagem horizontal no celular")
                    n = page.evaluate("(s)=>document.querySelectorAll('.tela:not([hidden]) :is('+s+')').length", CLICAVEL)
                    for i in range(min(n, 60)):
                        page.evaluate("id=>{$('#veu').classList.remove('on');ir(id)}", tid)
                        page.evaluate("$('#toast').style.display='none';clearTimeout($('#toast')._t)")
                        antes = _estado(page)
                        meta = page.evaluate("""([s,i])=>{const e=document.querySelectorAll('.tela:not([hidden]) :is('+s+')')[i];if(!e)return null;
                            return {txt:(e.textContent||e.getAttribute('aria-label')||e.className||'').trim().slice(0,40),seg:!!e.closest('.seg'),voltar:!!e.closest('.voltar'),
                                    campo:!!e.closest('input,textarea,select,.campos'),sw:e.classList.contains('switch'),sheet:e.dataset.sheet||'',atraso:!!(e.dataset.go&&e.dataset.msg)}}""", [CLICAVEL, i])
                        if not meta or meta["sw"]:
                            continue
                        logs.clear()
                        try:
                            page.evaluate("([s,i])=>document.querySelectorAll('.tela:not([hidden]) :is('+s+')')[i].click()", [CLICAVEL, i])
                        except Exception as e:
                            erros.append(f"{rot} clique '{meta['txt']}' falhou: {str(e)[:100]}")
                            continue
                        cliques += 1
                        page.wait_for_timeout(700 if meta.get("atraso") else 30)  # go com mensagem navega depois de 600 ms: esperar para não vazar para o próximo clique
                        for l in logs:
                            erros.append(f"{rot} ao clicar '{meta['txt']}': {l}")
                        depois = _estado(page)
                        if meta.get("sheet") and not depois["v"]:
                            erros.append(f"{rot} a folha '{meta['sheet']}' não abriu ao clicar em '{meta['txt']}'")
                        mudou = antes != depois or meta["seg"] or meta["campo"]
                        if not mudou:
                            page.wait_for_timeout(700)  # go com mensagem navega depois de 600 ms
                            mudou = _estado(page) != antes
                        if not mudou:
                            hist_dbg = page.evaluate("JSON.stringify(hist)")
                            erros.append(f"{rot} botão sem efeito: '{meta['txt']}' (não leva a lugar nenhum) [tela={antes['a']}, histórico={hist_dbg}]")
                    # gráficos e KPIs reagem ao filtro?
                    page.evaluate("id=>{$('#veu').classList.remove('on');ir(id)}", tid)
                    if page.evaluate("!!document.querySelector('.tela:not([hidden]) [data-var]')"):
                        bts = page.evaluate("[...document.querySelectorAll('.tela:not([hidden]) .seg button')].length")
                        vistos = set()
                        for j in range(bts):
                            page.evaluate("j=>document.querySelectorAll('.tela:not([hidden]) .seg button')[j].click()", j)
                            vistos.add(page.evaluate("[...document.querySelectorAll('.tela:not([hidden]) [data-var]')].map(w=>[...w.children].find(x=>!x.hidden)?.dataset.v).join(',')"))
                        if len(vistos) < 2:
                            erros.append(f"{rot} gráfico ou KPI não reage ao filtro")
                    # camada Como funciona
                    page.evaluate("id=>{$('#veu').classList.remove('on');ir(id);guiaLigar(true)}", tid)
                    logs.clear()
                    ng = page.evaluate("gEls.length")
                    for k in range(ng):
                        page.evaluate("k=>guiaNota(k,false)", k)
                    for l in logs:
                        erros.append(f"{rot} camada Como funciona: {l}")
                    page.evaluate("guiaLigar(false)")
                page.evaluate("sair()")
            # toggles no modo escuro
            if modo == "painel":
                page.evaluate("document.querySelector('[data-perfil]').click()")
                page.evaluate("tema('escuro')")
                alvo = page.evaluate("(()=>{for(const k of Object.keys(TELAS)){ir(k);if(document.querySelector('.tela:not([hidden]) .switch'))return k}return null})()")
                if alvo:
                    c = page.evaluate("""()=>{const s=document.querySelector('.tela:not([hidden]) .switch');s.classList.remove('on');const a=getComputedStyle(s).backgroundColor;
                        s.classList.add('on');const b=getComputedStyle(s).backgroundColor;const p=getComputedStyle(document.querySelector('.tela:not([hidden])')).backgroundColor;
                        const L=c=>{const m=c.match(/\\d+(\\.\\d+)?/g).map(Number).slice(0,3).map(v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*m[0]+.7152*m[1]+.0722*m[2]};
                        const r=(x,y)=>(Math.max(L(x),L(y))+.05)/(Math.min(L(x),L(y))+.05);return {on_off:r(a,b),on_fundo:r(b,getComputedStyle(document.body).backgroundColor)}}""")
                    if c["on_off"] < 2.2:
                        erros.append(f"toggle no modo escuro: on e off parecidos (contraste {c['on_off']:.1f}:1, mínimo 2,2:1)")
                    if c["on_fundo"] < 3:
                        erros.append(f"toggle ligado no modo escuro quase some no fundo (contraste {c['on_fundo']:.1f}:1)")
                page.evaluate("tema('claro')")
            for l in logs:
                erros.append(f"[{modo}] {l}")
            ctx.close()
        nav.close()
    return erros, avisos, cliques


def revisar(caminho, silencioso=False):
    import os
    caminho = os.path.abspath(caminho)
    htm = open(caminho, encoding="utf8").read()
    erros, avisos = estatico(htm)
    d_erros, d_avisos, cliques = dinamico(caminho)
    avisos += d_avisos
    if d_erros:
        erros += d_erros
    erros = list(dict.fromkeys(erros))
    if not silencioso:
        for a in avisos:
            print(f"REVISOR aviso: {a}")
        for e in erros[:40]:
            print(f"REVISOR erro: {e}")
        if len(erros) > 40:
            print(f"REVISOR: mais {len(erros) - 40} erros")
        print(f"REVISOR: {'REPROVADO' if erros else 'aprovado'}: {len(erros)} erro(s); {cliques} cliques automáticos" + ("" if d_erros is not None else " (sem navegador)"))
    return erros, cliques, d_erros is not None


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("uso: revisar_prototipo.py arquivo.html")
    e, _, _ = revisar(sys.argv[1])
    sys.exit(1 if e else 0)
