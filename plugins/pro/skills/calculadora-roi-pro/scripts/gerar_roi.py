#!/usr/bin/env python3
"""Gera a calculadora de ROI de PRO: uma página HTML única, com premissas editáveis, custo da dor com conta aberta,
ganho e payback por opção. O ganho de cada opção NÃO é uma porcentagem solta: vem dos efeitos da opção sobre as premissas
do cliente (de X para Y, com fonte e o motivo), e o ganho é a diferença entre o custo de hoje e o custo com os números "depois".

Uso: python3 gerar_roi.py entrada.json saida.html
Entrada (JSON):
 cliente, titulo?, evento_critico?, falas?[{texto,quem}], rodape?
 premissas[{id, rotulo, valor, unidade, fonte(cliente|estimativa|benchmark), nota?}]   (unidade "%" entra nas contas como fração)
 linhas[{nome, fatores[ids]?, complemento[ids]?, diferenca[[id_a,id_b]]?, constante?, fonte_conta?}]
     valor da linha = constante × produto(fatores) × produto(1 − complemento) × produto(a − b)
 opcoes[{nome, descricao?, preco?, indireto?, herda?(nome de outra opção), efeitos[{premissa, para, fonte, porque, indicador?}]}]
     opção sem `indireto` precisa de efeitos; `reducao` (percentual solto) não é aceito.
"""
import json, sys, html

FONTES = ("cliente", "estimativa", "benchmark")


def resolver_efeitos(opcoes, erros):
    por_nome = {o["nome"]: o for o in opcoes}
    prontos = {}

    def resolve(nome, pilha=()):
        if nome in prontos:
            return prontos[nome]
        if nome in pilha:
            erros.append(f"opção '{nome}': herda de si mesma (ciclo)")
            return []
        o = por_nome.get(nome)
        if o is None:
            erros.append(f"opção herdada '{nome}' não existe")
            return []
        base = []
        if o.get("herda"):
            base = [dict(e, herdado=True) for e in resolve(o["herda"], pilha + (nome,))]
        proprios = {e["premissa"]: e for e in o.get("efeitos", [])}
        merged = [e for e in base if e["premissa"] not in proprios] + list(proprios.values())
        prontos[nome] = merged
        return merged

    for o in opcoes:
        o["efeitos"] = resolve(o["nome"])


def validar(d):
    erros, avisos = [], []
    P = {p["id"]: p for p in d["premissas"]}
    for p in d["premissas"]:
        if p.get("fonte") not in FONTES:
            erros.append(f"premissa '{p['id']}' sem fonte válida (cliente, estimativa ou benchmark)")
    usados = set()
    for l in d["linhas"]:
        for chave in ("fatores", "complemento"):
            for f in l.get(chave, []):
                usados.add(f)
                if f not in P: erros.append(f"linha '{l['nome']}': '{f}' ({chave}) não existe nas premissas")
        for par in l.get("diferenca", []):
            for f in par:
                usados.add(f)
                if f not in P: erros.append(f"linha '{l['nome']}': '{f}' (diferença) não existe nas premissas")
        if not (l.get("fatores") or l.get("diferenca")):
            erros.append(f"linha '{l['nome']}': sem fatores nem diferença")
    for pid in P:
        if pid not in usados:
            avisos.append(f"premissa '{pid}' não entra em nenhuma linha de custo")
    for o in d["opcoes"]:
        if "reducao" in o:
            erros.append(f"opção '{o['nome']}': percentual de redução solto não é aceito; descreva os efeitos sobre as premissas (de X para Y, com fonte e motivo)")
    resolver_efeitos(d["opcoes"], erros)
    for o in d["opcoes"]:
        if not o.get("indireto") and not o["efeitos"]:
            erros.append(f"opção '{o['nome']}': sem efeitos. Defina quais premissas do cliente mudam, para quanto (a meta do indicador, quando houver), com a fonte e o motivo")
        for e in o["efeitos"]:
            nome = f"opção '{o['nome']}', efeito em '{e.get('premissa')}'"
            if e.get("premissa") not in P:
                erros.append(f"{nome}: premissa não existe"); continue
            if e.get("premissa") not in usados:
                erros.append(f"{nome}: a premissa não entra em nenhuma linha de custo, então o efeito não gera ganho")
            if not isinstance(e.get("para"), (int, float)):
                erros.append(f"{nome}: falta o valor 'para'")
            elif P[e["premissa"]].get("unidade") == "%" and not 0 <= e["para"] <= 100:
                erros.append(f"{nome}: percentual deve ficar entre 0 e 100")
            elif e["para"] == P[e["premissa"]]["valor"] and not e.get("herdado"):
                erros.append(f"{nome}: o valor 'para' é igual ao de hoje; o efeito não muda nada")
            if e.get("fonte") not in FONTES:
                erros.append(f"{nome}: sem fonte válida (cliente, estimativa ou benchmark)")
            if not (e.get("porque") or "").strip():
                erros.append(f"{nome}: falta o motivo (como a solução produz essa mudança)")
    return erros, avisos


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    erros, avisos = validar(d)
    for a in avisos:
        print("AVISO: " + a)
    if erros:
        print("\n".join("ERRO: " + x for x in erros)); sys.exit(1)
    dados = json.dumps(d, ensure_ascii=False)
    titulo = html.escape(d.get("titulo") or f"Quanto custa a dor de {d['cliente']} e quanto cada caminho devolve")
    page = TEMPLATE.replace("__DADOS__", dados.replace("</", "<\\/")).replace("__TITULO__", titulo).replace("__CLIENTE__", html.escape(d["cliente"]))
    open(sys.argv[2], "w", encoding="utf-8").write(page)
    print("gerado:", sys.argv[2])


TEMPLATE = r'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Calculadora de ROI · __CLIENTE__</title>
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;800&display=swap" rel="stylesheet">
<style>
:root{--bg:#0E0E0E;--card:#1A1A1A;--line:#2C2C2C;--tx:#F4F4F4;--mut:#A8A8A8;--or:#F47B28;--or2:#E8650A;--ok:#6CC070;--warn:#F2C14E}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--tx);font-family:Montserrat,system-ui,sans-serif;line-height:1.45}
main{max-width:1080px;margin:0 auto;padding:32px 20px 64px}
h1{font-size:28px;font-weight:800;margin:0 0 6px}h2{font-size:15px;letter-spacing:.08em;text-transform:uppercase;color:var(--or);margin:36px 0 12px}
.sub{color:var(--mut);margin:0 0 20px}.grid{display:grid;gap:14px}.g2{grid-template-columns:1fr 1fr}.g3{grid-template-columns:repeat(3,1fr)}
@media(max-width:760px){.g2,.g3{grid-template-columns:1fr}}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px}
.big{font-size:40px;font-weight:800;color:var(--or);line-height:1.1}.lab{color:var(--mut);font-size:13px}
table{width:100%;border-collapse:collapse;font-size:14px}th,td{text-align:left;padding:9px 8px;border-bottom:1px solid var(--line);vertical-align:middle}th{color:var(--mut);font-weight:600;font-size:12px}
tr.opt td{border-top:2px solid var(--line);padding-top:14px}
input[type=number]{width:110px;background:#0E0E0E;color:var(--tx);border:1px solid var(--line);border-radius:8px;padding:7px 9px;font:inherit}input[type=number]:focus{outline:2px solid var(--or);border-color:var(--or)}
.tag{font-size:11px;padding:3px 8px;border-radius:99px;border:1px solid var(--line);color:var(--mut);white-space:nowrap}.tag.cliente{color:var(--ok);border-color:var(--ok)}.tag.estimativa{color:var(--warn);border-color:var(--warn)}.tag.benchmark{color:#8FB8FF;border-color:#8FB8FF}
.conta{color:var(--mut);font-size:12px}.bar{height:10px;background:var(--line);border-radius:6px;overflow:hidden}.bar>i{display:block;height:100%;background:linear-gradient(90deg,var(--or),var(--or2))}
.right{text-align:right}.aviso{color:var(--warn);font-size:13px;margin-top:8px}blockquote{margin:0 0 8px;padding-left:12px;border-left:3px solid var(--or);color:var(--tx)}
button{background:var(--or);border:0;color:#111;font:inherit;font-weight:600;border-radius:8px;padding:8px 14px;cursor:pointer}small{color:var(--mut)}
</style></head><body><main>
<h1>__TITULO__</h1><p class="sub" id="evento"></p>
<div class="grid g3" id="resumo"></div>
<h2>1. Premissas (edite na tela)</h2>
<div class="card"><table id="prem"><thead><tr><th>Premissa</th><th>Valor</th><th>Fonte</th></tr></thead><tbody></tbody></table>
<p class="conta">Só números do cliente ou estimativas marcadas. Se o cliente não reconhece a premissa, não acredita no resultado: corrija na hora.</p></div>
<h2>2. Custo da dor hoje, com a conta aberta</h2>
<div class="card"><table id="linhas"><thead><tr><th>Linha</th><th>Conta</th><th class="right">R$/mês</th></tr></thead><tbody></tbody><tfoot></tfoot></table></div>
<h2>3. O que cada caminho devolve</h2>
<div class="card"><table id="ops"><thead><tr><th>Caminho e o que muda</th><th>Hoje</th><th>Depois</th><th>Fonte</th><th class="right">Ganho/mês</th><th class="right">Preço</th><th class="right">Payback</th></tr></thead><tbody></tbody></table>
<p class="conta" id="ops-nota"></p><div id="alerta" class="aviso"></div></div>
<h2>4. Custo de não fazer nada</h2><div class="grid g2" id="nada"></div>
<div id="falas"></div>
<p class="conta" id="rodape"></p>
</main>
<script>
const D=__DADOS__;
const fmt=n=>'R$ '+Math.round(n).toLocaleString('pt-BR');const num=n=>(+n).toLocaleString('pt-BR',{maximumFractionDigits:2});
const el=(s)=>document.querySelector(s);
const FONTE={cliente:'o cliente disse',estimativa:'estimativa',benchmark:'benchmark'};
const PM={};D.premissas.forEach(p=>PM[p.id]=p);
const P={};D.premissas.forEach(p=>P[p.id]=p.valor);
const E=D.opcoes.map(o=>(o.efeitos||[]).map(e=>e.para));
const un=id=>PM[id].unidade||'';
const v=(id,X)=>PM[id].unidade==='%'?X[id]/100:X[id];
function linhaVal(l,X){let r=l.constante||1;(l.fatores||[]).forEach(f=>r*=v(f,X));(l.complemento||[]).forEach(f=>r*=1-v(f,X));(l.diferenca||[]).forEach(([a,b])=>r*=v(a,X)-v(b,X));return r}
const total=X=>D.linhas.reduce((a,l)=>a+linhaVal(l,X),0);
function contaTxt(l){const t=[];(l.fatores||[]).forEach(f=>t.push(num(P[f])+' '+un(f)));(l.complemento||[]).forEach(f=>t.push('(1 − '+num(P[f])+' '+un(f)+')'));(l.diferenca||[]).forEach(([a,b])=>t.push('('+num(P[a])+' − '+num(P[b])+' '+un(a)+')'));if(l.constante)t.push(num(l.constante));return t.join(' × ')}
if(D.evento_critico)el('#evento').textContent='Por que agora: '+D.evento_critico;
const tb=el('#prem tbody');
D.premissas.forEach(p=>{const tr=document.createElement('tr');
 tr.innerHTML=`<td>${p.rotulo}${p.nota?`<br><small>${p.nota}</small>`:''}</td><td><input type="number" step="any" value="${p.valor}" data-id="${p.id}"> <small>${p.unidade||''}</small></td><td><span class="tag ${p.fonte}">${FONTE[p.fonte]}</span></td>`;tb.appendChild(tr)});
tb.addEventListener('input',e=>{const i=e.target.dataset.id;if(i){P[i]=parseFloat(e.target.value)||0;calc()}});
el('#ops tbody').addEventListener('input',e=>{const i=e.target.dataset.o;if(i!==undefined){E[i][e.target.dataset.j]=parseFloat(e.target.value)||0;calc()}});
function construirOpcoes(){const body=el('#ops tbody');
 D.opcoes.forEach((o,i)=>{
  const tr=document.createElement('tr');tr.className='opt';
  tr.innerHTML=`<td><b>${o.nome}</b><br><small>${o.descricao||''}</small></td><td colspan="3" class="conta" id="d${i}"></td><td class="right" id="g${i}"></td><td class="right">${o.preco?fmt(o.preco):'<small>após a validação</small>'}</td><td class="right" id="pb${i}"></td>`;body.appendChild(tr);
  (o.efeitos||[]).forEach((e,j)=>{const r=document.createElement('tr');
   r.innerHTML=`<td class="conta">↳ ${PM[e.premissa].rotulo}<br><small>${e.porque}${e.indicador?' · indicador: '+e.indicador:''}${e.herdado?' · mantido da opção anterior':''}</small></td><td id="h${i}_${j}"></td><td><input type="number" step="any" value="${e.para}" data-o="${i}" data-j="${j}"> <small>${un(e.premissa)}</small></td><td><span class="tag ${e.fonte}">${FONTE[e.fonte]}</span></td><td colspan="3"></td>`;body.appendChild(r)})})}
function calc(){
 const cl=D.linhas.map(l=>({l,v:linhaVal(l,P)}));const mes=cl.reduce((a,x)=>a+x.v,0);const ano=mes*12;
 el('#linhas tbody').innerHTML=cl.map(({l,v})=>`<tr><td>${l.nome}</td><td class="conta">${contaTxt(l)}${l.fonte_conta?' · '+l.fonte_conta:''}</td><td class="right">${fmt(v)}</td></tr>`).join('');
 el('#linhas tfoot').innerHTML=`<tr><th>Custo da dor</th><th></th><th class="right">${fmt(mes)}/mês · ${fmt(ano)}/ano</th></tr>`;
 if(!el('#ops tbody').children.length)construirOpcoes();
 const ops=D.opcoes.map((o,i)=>{let g=0;if(!o.indireto){const X=Object.assign({},P);(o.efeitos||[]).forEach((e,j)=>X[e.premissa]=E[i][j]);g=mes-total(X)}
  const pb=(o.preco&&g>0)?o.preco/g:null;return{o,g,pb,i}});
 ops.forEach(({o,g,pb,i})=>{
  el('#d'+i).textContent=o.indireto?'Ganho indireto: a decisão (custo indireto de decidir sem dado)':(mes>0?'Reduz '+Math.round(100*g/mes)+'% do custo da dor (resultado da conta, não uma premissa)':'');
  el('#g'+i).textContent=o.indireto?'—':fmt(g);el('#pb'+i).textContent=pb?('~'+num(pb)+' meses'):'—';
  (o.efeitos||[]).forEach((e,j)=>{el('#h'+i+'_'+j).textContent=num(P[e.premissa])+' '+un(e.premissa)})});
 el('#ops-nota').textContent='Ganho = custo de hoje − custo com os números "depois". O "depois" vem da meta do indicador ou de estimativa marcada, e começa conservador: é melhor o cliente subir o número na reunião do que a Fluxo ter de baixar. Payback = preço da opção ÷ ganho mensal.';
 const longo=ops.filter(x=>x.pb&&x.pb>12&&/constru/i.test(x.o.nome));
 el('#alerta').textContent=longo.length?'Payback acima de 12 meses em Exploração + Construção: rever o recorte ou recomendar só a Exploração. Não force a conta.':'';
 el('#resumo').innerHTML=`<div class="card"><div class="lab">Custo da dor por mês</div><div class="big">${fmt(mes)}</div></div><div class="card"><div class="lab">Custo da dor por ano</div><div class="big">${fmt(ano)}</div></div><div class="card"><div class="lab">Custo de não fazer nada em 12 meses</div><div class="big">${fmt(ano)}</div></div>`;
 const max=Math.max(...ops.map(x=>x.g||0),1);
 el('#nada').innerHTML=`<div class="card"><div class="lab">Sem agir, em 12 meses</div><div class="big">${fmt(ano)}</div><p class="conta">${fmt(mes)} por mês, todo mês.</p></div><div class="card"><div class="lab">Ganho mensal por opção</div>${ops.filter(x=>!x.o.indireto).map(x=>`<p style="margin:10px 0 4px">${x.o.nome} · ${fmt(x.g)}/mês</p><div class="bar"><i style="width:${Math.max(0,Math.round(100*x.g/max))}%"></i></div>`).join('')}</div>`}
(D.falas||[]).length&&(el('#falas').innerHTML='<h2>Nas palavras do cliente</h2><div class="card">'+D.falas.map(f=>`<blockquote>“${f.texto}” <small>— ${f.quem||''}</small></blockquote>`).join('')+'</div>');
el('#rodape').textContent=D.rodape||'Estimativa para ajustar juntos, não uma promessa. O resultado será medido de verdade na Resolução.';
calc();
</script></body></html>'''
if __name__ == "__main__":
    main()
