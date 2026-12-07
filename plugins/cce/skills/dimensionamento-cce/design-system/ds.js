const NOTAS=__NOTAS__,MENU=__MENU__,INI=__INI__,TELAS=__TELAS__,ROOT=document.documentElement;
let perfil=null,hist=[],atual=null;
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
function modoDe(id){return TELAS[id]?TELAS[id].plat:'painel'}
function ir(id,voltando){if(!TELAS[id])return;clearTimeout(window._goT);if(atual&&!voltando&&atual!==id)hist.push(atual);atual=id;const m=modoDe(id);
 $('#app').classList.toggle('modo-app',m==='app');
 $$('.tela').forEach(t=>t.hidden=t.id!=id);
 $('#cam').innerHTML='<span>'+$('#side .ws b').textContent+'</span><span>/</span><b>'+TELAS[id].t+'</b>';
 $$('.alt').forEach(b=>b.classList.toggle('on',b.dataset.m===m));
 montarMenu(m);$('#stage').scrollTop=0;window.scrollTo(0,0);if(document.body.classList.contains('guia-on'))guiaRender()}
function montarMenu(m){const itens=(MENU[perfil]||{})[m]||[];
 if(m==='app'){$('#tabbar').innerHTML=itens.slice(0,5).map(([id,t,ic])=>'<a data-t="'+id+'">'+ic+'<span>'+t+'</span></a>').join('')}
 else{$('#side nav').innerHTML='<div class="rot">Menu</div>'+itens.map(([id,t,ic])=>'<a data-t="'+id+'">'+ic+'<span>'+t+'</span></a>').join('')}
 $$('#side a,#tabbar a').forEach(a=>{a.classList.toggle('on',a.dataset.t==atual||(TELAS[atual]&&TELAS[atual].pai==a.dataset.t));a.onclick=()=>{hist=[];ir(a.dataset.t)}})}
function entrar(p,m){perfil=p;hist=[];atual=null;$('#login').style.display='none';$('#app').classList.add('on');
 $$('.quem').forEach(e=>e.textContent=p);$$('.ini').forEach(e=>e.textContent=(p[0]||'?').toUpperCase());
 const ini=INI[p];const modo=m||(ini.app&&!ini.painel?'app':ini.painel?'painel':'app');
 const dois=ini.app&&ini.painel;$$('.ctl .seg').forEach(b=>b.style.display=dois?'':'none');ir(ini[modo])}
function variar(sg){const f=sg.dataset.f,rot=sg.textContent.trim(),t=sg.closest('.tela')||document;
 t.querySelectorAll('[data-var]').forEach(w=>{const vs=[...w.children].filter(x=>x.dataset.v!==undefined);const a=f==='*'?vs[0]:vs.find(x=>x.dataset.v===rot);if(a)vs.forEach(x=>x.hidden=x!==a)});setTimeout(()=>{if(document.body.classList.contains('guia-on'))guiaRender()},0)}
function aviso(m){const t=$('#toast');t.innerHTML=m;t.style.display='flex';clearTimeout(t._t);t._t=setTimeout(()=>t.style.display='none',2400)}
function abrir(id){const s=$('#sh-'+id),c=s&&((s.content||s).firstElementChild);if(!c){ir('em-construcao-'+modoDe(atual));return}$('#veu').innerHTML='';$('#veu').appendChild(c.cloneNode(true));$('#veu').classList.add('on');
 $$('#veu [data-fechar]').forEach(b=>b.onclick=()=>$('#veu').classList.remove('on'))}
function tema(t){ROOT.dataset.tema=t;try{localStorage.setItem('tema-proto',t)}catch(e){}}
tema((()=>{try{return localStorage.getItem('tema-proto')}catch(e){return null}})()||ROOT.dataset.tema||'claro');
$$('[data-perfil]').forEach(b=>b.onclick=()=>entrar(b.dataset.perfil));
function sair(){$('#veu').classList.remove('on');$('#app').classList.remove('on','modo-app');$('#login').style.display='grid';hist=[];atual=null}
$$('.trocar').forEach(b=>b.onclick=sair);
$$('.alt').forEach(b=>b.onclick=()=>{const id=INI[perfil][b.dataset.m];if(id){hist=[];ir(id)}});
$$('.tema').forEach(b=>b.onclick=()=>tema(ROOT.dataset.tema==='escuro'?'claro':'escuro'));
document.addEventListener('click',e=>{
 const v=e.target.closest('.voltar');if(v){$('#veu').classList.remove('on');const h=hist.pop();if(h)ir(h,true);else if(INI[perfil]&&INI[perfil][modoDe(atual)]===atual)sair();else ir(INI[perfil][modoDe(atual)],true);return}
 const sw=e.target.closest('.switch');if(sw){sw.classList.toggle('on');return}
 const sg=e.target.closest('.seg button');if(sg){sg.parentNode.querySelectorAll('button').forEach(x=>x.classList.remove('on'));sg.classList.add('on');
  const f=sg.dataset.f,alvo=sg.closest('.filtravel');variar(sg);
  if(!alvo){const rot=sg.textContent.trim();let n=sg.parentNode.nextElementSibling;while(n&&!n.classList.contains('seg')){if(n.dataset.aba!==undefined)n.hidden=!n.dataset.aba.split('|').includes(rot);
   if(!n.hidden)n.querySelectorAll('[data-st]').forEach(r=>r.style.display=(!f||f==='*'||r.dataset.st.toLowerCase().includes(f.toLowerCase()))?'':'none');n=n.nextElementSibling}return}
  if(alvo)alvo.querySelectorAll('[data-st]').forEach(r=>r.style.display=(!f||f==='*'||r.dataset.st.toLowerCase().includes(f.toLowerCase()))?'':'none');return}
 const fe=e.target.closest('[data-fechar]');if(fe){$('#veu').classList.remove('on');}
 const el=e.target.closest('[data-go],[data-sheet],button.btn,.add,.atalho,.item:has(.seta),.heroi .acoes-h button');if(!el||el.dataset.perfil||el.closest('#side')||el.closest('#tabbar'))return;
 if(el.closest('.tela,#veu')&&!el.dataset.go&&!el.dataset.sheet&&!el.dataset.msg&&!el.dataset.mostrar&&el.dataset.fechar===undefined&&!el.classList.contains('voltar')&&!el.classList.contains('add')){$('#veu').classList.remove('on');ir('em-construcao-'+modoDe(atual));return}
 if(el.dataset.sheet){abrir(el.dataset.sheet);return}
 const m=el.dataset.msg,alvo=el.dataset.mostrar;
 if(alvo){$$('.tela:not([hidden]) .resultado').forEach(r=>{if(r.dataset.alvo==alvo)r.hidden=false})}
 if(m)aviso('<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M5 13l4 4L19 7"/></svg>'+m);
 if(el.dataset.go){$('#veu').classList.remove('on');clearTimeout(window._goT);window._goT=setTimeout(()=>ir(el.dataset.go),m?600:0)}});
document.addEventListener('input',e=>{const b=e.target.closest('.busca input');if(!b)return;const alvo=b.closest('.filtravel');if(!alvo)return;const q=b.value.toLowerCase();
 alvo.querySelectorAll('[data-st]').forEach(r=>r.style.display=r.textContent.toLowerCase().includes(q)?'':'none')});

/* ---- camada "Como funciona": marcadores, balão da nota e gaveta vertical da tela ---- */
const ESC=t=>String(t==null?'':t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let gAtivo=-1,gEls=[];
const lis=a=>a&&a.length?'<ul>'+a.map(x=>'<li>'+ESC(x)+'</li>').join('')+'</ul>':'';
const sel=(r,t)=>t&&(Array.isArray(t)?t.length:true)?'<div class="gl"><small>'+r+'</small>'+(Array.isArray(t)?lis(t):'<p>'+ESC(t)+'</p>')+'</div>':'';
function guiaRender(){
 $$('.gm').forEach(m=>m.remove());$$('.g-on').forEach(e=>e.classList.remove('g-on'));$('#guia-pop').hidden=true;gAtivo=-1;
 const on=document.body.classList.contains('guia-on'),gav=$('#guia-gav');
 if(!on||!atual||!NOTAS[atual]){gav.hidden=true;return}
 const N=NOTAS[atual],tela=$('.tela:not([hidden])');gEls=tela?[...tela.querySelectorAll('[data-g]')].filter(e=>!e.closest('[hidden]')):[];
 gEls.forEach((e,i)=>{const m=document.createElement('i');m.className='gm';m.textContent=i+1;m.setAttribute('aria-hidden','true');e.prepend(m)});
 const g=N.geral,tag=g.auto?'<span class="gtag">Inferido · a confirmar</span>':'<span class="gtag ok">Descrito</span>';
 gav.innerHTML='<header><div><small>Como funciona</small><b>'+ESC(g.titulo)+'</b></div>'+tag+'<button class="ib" id="g-min" aria-label="Recolher">−</button><button class="ib" id="g-fim" aria-label="Fechar">×</button></header>'+
 '<div class="gcols"><div class="gcol">'+sel('Objetivo',g.objetivo)+sel('Quem acessa',g.quem)+'</div>'+
 '<div class="gcol">'+sel('Regras da tela',g.regras)+sel('De onde vêm os dados',g.dados)+'</div>'+
 '<div class="gcol">'+sel('Permissões',g.permissoes)+sel('O que não pode ser feito',g.nao_pode)+sel('Leva a',g.saidas)+'</div>'+
 '<div class="gcol gnav"><div class="gl"><small>Elementos explicados ('+gEls.length+')</small>'+(gEls.length?gEls.map((e,i)=>'<button data-gi="'+i+'"><i>'+(i+1)+'</i>'+ESC((N.itens[e.dataset.g]||{}).titulo||'Elemento')+'</button>').join(''):'<p>Nenhum elemento anotado nesta tela.</p>')+'</div></div></div>';
 gav.hidden=false;gav.classList.remove('min');
 $('#g-fim').onclick=()=>guiaLigar(false);$('#g-min').onclick=()=>{gav.classList.toggle('min');document.body.classList.toggle('guia-min',gav.classList.contains('min'))};
 $$('#guia-gav [data-gi]').forEach(b=>b.onclick=()=>guiaNota(+b.dataset.gi,true))}
function guiaNota(i,rolar){
 if(i<0||i>=gEls.length)return;gAtivo=i;const e=gEls[i],n=NOTAS[atual].itens[e.dataset.g]||{};
 $$('.gm').forEach((m,k)=>m.classList.toggle('on',k===i));$$('.g-on').forEach(x=>x.classList.remove('g-on'));e.classList.add('g-on');
 if(rolar)e.scrollIntoView({block:'center',behavior:'smooth'});
 const p=$('#guia-pop');
 p.innerHTML='<header><i class="gn">'+(i+1)+'</i><b>'+ESC(n.titulo||'Elemento')+'</b>'+(n.auto?'<span class="gtag">Inferido</span>':'')+'<button class="ib" id="g-x" aria-label="Fechar">×</button></header>'+
 sel('Ao clicar',n.clique)+sel('De onde vem a informação',n.origem)+sel('Regras',n.regras)+sel('Permissão',n.permissao)+sel('Não pode',n.nao_pode)+
 '<footer><button class="btn peq" id="g-a"'+(i?'':' disabled')+'>Anterior</button><span>'+(i+1)+' de '+gEls.length+'</span><button class="btn peq" id="g-p"'+(i<gEls.length-1?'':' disabled')+'>Próximo</button></footer>';
 p.hidden=false;$('#g-x').onclick=()=>{p.hidden=true;$$('.gm.on,.g-on').forEach(x=>x.classList.remove('on','g-on'))};$('#g-a').onclick=()=>guiaNota(i-1,true);$('#g-p').onclick=()=>guiaNota(i+1,true);
 const gv=$('#guia-gav'),lar=innerWidth>900&&!gv.hidden?gv.offsetWidth+16:20;p.style.left='auto';p.style.right=lar+'px'}
function guiaLigar(v){document.body.classList.toggle('guia-on',v);if(!v)document.body.classList.remove('guia-min');guiaRender()}
$$('.guia-bt').forEach(b=>b.onclick=()=>guiaLigar(!document.body.classList.contains('guia-on')));
document.addEventListener('click',e=>{
 if(!document.body.classList.contains('guia-on')||e.target.closest('#guia-pop,#guia-gav'))return;
 const g=e.target.closest('.tela [data-g]');
 if(g){e.preventDefault();e.stopPropagation();const i=gEls.indexOf(g);if(i>=0)guiaNota(i,false);return}
 if(e.target.closest('.tela [data-go],.tela [data-sheet],.tela button.btn,.tela .add,.tela .switch')){e.preventDefault();e.stopPropagation()}},true);
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&document.body.classList.contains('guia-on')){if(!$('#guia-pop').hidden)$('#guia-pop').hidden=true;else guiaLigar(false)}});
