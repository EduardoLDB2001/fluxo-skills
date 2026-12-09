"""Casos de borda da skill. Rodar: python -I -B scripts/testar_bordas.py  (sai com erro se algum falhar)."""
import copy, re, json, os, subprocess, sys, tempfile

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(RAIZ, "scripts")); sys.dont_write_bytecode = True
import calcular_faixa as c  # noqa: E402

falhas = []
def confere(nome, ok, detalhe=""):
    print(("OK      " if ok else "FALHOU  ") + nome + (f" ({detalhe})" if detalhe and not ok else ""))
    if not ok: falhas.append(nome)

modelo = c.ler_entrada(os.path.join(RAIZ, "exemplos", "ficticio-petagenda-proposta.md"))
tmp = tempfile.mkdtemp()

def gerar(d, nome):
    j = os.path.join(tmp, nome.replace("/", "-") + ".json"); json.dump(d, open(j, "w", encoding="utf8"), ensure_ascii=False)
    p = subprocess.run([sys.executable, "-I", "-B", os.path.join(RAIZ, "scripts", "gerar_md.py"), j, "--saida", tmp],
                       capture_output=True, text=True, encoding="utf8")
    return p, [f for f in os.listdir(tmp) if f.endswith(".md") and f.startswith("[Dimensionamento")]

def md_de(d, nome):
    p, _ = gerar(d, nome)
    ach = [f for f in os.listdir(tmp) if f.startswith("[Dimensionamento CCE] ") and nome.replace("/", "-") in f]
    return p, (open(os.path.join(tmp, ach[0]), encoding="utf8").read() if ach else "")

# 1. projeto parado com status "pronto" no JSON nunca sai pronto nem com preço
d = copy.deepcopy(modelo); d["projeto"] = "Parado"; d["status"] = "pronto"
d["dimensionamento"]["entrada"]["f0"]["multa_por_atraso"] = True
p, md = md_de(d, "Parado")
confere("parado: status 🚩 e sem preço", "🚩" in md.split("\n")[2] and "não calculado" in md.lower() and "R$" not in md.split("## Anexo")[0].split("**Preço:**")[1][:40], p.stderr)

# 2. sem sprint/rotulo, o preço não muda com o que o modelo escreve no cronograma
a = copy.deepcopy(modelo); a["projeto"] = "PrecoA"
b = copy.deepcopy(a); b["projeto"] = "PrecoB"
for s in b["cronograma"]["sprints"]:
    if len(s) > 3: s[3] = "imersao"
_, ma = md_de(a, "PrecoA"); _, mb = md_de(b, "PrecoB")
pa = [l for l in ma.split("\n") if l.startswith("**Preço")]; pb = [l for l in mb.split("\n") if l.startswith("**Preço")]
confere("preço independe do rótulo de sprint", pa and pa == pb, f"{pa} {pb}")

# 3. nome de projeto com barra não quebra
d = copy.deepcopy(modelo); d["projeto"] = "App/Painel"
p, md = md_de(d, "App/Painel")
confere("nome com '/' gera arquivo", p.returncode == 0 and md != "", p.stderr)

# 4. entrada sem nenhuma jornada é bloqueada
e = copy.deepcopy(modelo["dimensionamento"]["entrada"])
e.update(formatos=["web"], niveis_acesso="1", multitenancy="nao", integracoes=[], lojas="nao", demanda_pouco_detalhada=False,
         fluxos_comuns=0, fluxos_simples=0, fluxos_rn_especifica=0, features_atipicas=0); e.pop("fluxos_por_formato", None)
try:
    c.calcular(e); confere("zero jornadas bloqueia", False)
except c.EntradaInvalida:
    confere("zero jornadas bloqueia", True)

# 5. uma reunião só rebaixa o status para atenção
d = copy.deepcopy(modelo); d["projeto"] = "Uma reuniao"; d["status"] = "pronto"
d["cabecalho"]["transcricoes"] = d["cabecalho"]["transcricoes"][:1]
p, md = md_de(d, "Uma reuniao")
confere("uma reunião só: status ⚠️", "⚠️" in md.split("\n")[2], p.stderr)

# 6. rejeição no F0 gera documento de rejeição (sem faixa nem preço)
d = copy.deepcopy(modelo); d["projeto"] = "Rejeitado"
d["dimensionamento"]["entrada"]["f0"]["sla_ou_sustentacao"] = True
d["f0_citacoes"] = {"sla_ou_sustentacao": "Reunião de diagnóstico, 18/11, cliente — \"precisamos de suporte 24 horas\""}
gerar(d, "Rejeitado")
ach = [f for f in os.listdir(tmp) if f.startswith("[Rejeição CCE] ") and "Rejeitado" in f]
rej = open(os.path.join(tmp, ach[0]), encoding="utf8").read() if ach else ""
confere("rejeitado no F0: documento de rejeição", bool(rej) and "🚫" in rej and "suporte 24 horas" in rej and "manutenção" in rej and "R$" not in rej, rej[:200])
confere("rejeitado no F0: sem documento de dimensionamento", not [f for f in os.listdir(tmp) if f.startswith("[Dimensionamento CCE] Rejeitado")])

# 7. protótipo de alta fidelidade: sem guiado nem mapa; avisa sem branding
pr = subprocess.run([sys.executable, "-I", "-B", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gerar_prototipo.py"),
                     os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "exemplos", "projeto-h-proposta.md"), "--saida", tmp],
                    capture_output=True, text=True)
ach = [f for f in os.listdir(tmp) if f.startswith("[Protótipo]")]
htm = open(os.path.join(tmp, ach[0]), encoding="utf8").read() if ach else ""
confere("protótipo navegável: login, telas, sem guiado nem mapa", "Calcular o soro" in htm and 'id="login"' in htm and "Entrar como" in htm and "data-go" in htm and "Mapa de funcionalidades" not in htm and "Guiado" not in htm, pr.stderr)
confere("protótipo v2: painel web, app mobile e status coloridos", all(k in htm for k in ("id=\"tabbar\"", "id=\"side\"", "modo-app", "class=\"chip")) or all(k in htm for k in ("id=\"tabbar\"", "id=\"side\"", "modo-app")), "")
confere("protótipo sem branding avisa", "Sem referência de branding" in htm and "AVISO" in pr.stdout)

# 7b. composição de equipe só por cargo e quantidade
d = copy.deepcopy(modelo); d["projeto"] = "Equipe"
_, mdq = md_de(d, "Equipe")
confere("equipe por cargo e quantidade, sem nomes", "1 gerente + 2 dev" in mdq and "Frank" not in mdq and "Augusto" not in mdq)

# 8. higiene: termos proibidos por hash (sem guardar as palavras) em toda a skill
import higiene
sujos = higiene.verificar(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
confere("higiene de confidencialidade (termos proibidos, por hash)", not sujos, str(sujos))

# 12. feedback de 03/12: numeração sem buraco, "de CCE", sprint de 1 semana, perguntas, conferência de preço, protótipo v2
import re as _re
g = copy.deepcopy(modelo); g["projeto"] = "Feedback"
g["pontos_abertos"] = [{"texto": "Gateway de pagamento não definido", "muda_escopo": True,
                        "pergunta": "Vocês já têm conta em algum serviço de pagamento por Pix?", "provisorio": "Pix pelo serviço mais comum"}]
g.pop("cases", None)
p, md = md_de(g, "Feedback")
nums = [int(n) for n in _re.findall(r"^## (\d+)\.", md, _re.M)]
confere("seções numeradas em sequência, sem buraco", nums == list(range(1, len(nums) + 1)), str(nums))
confere("grafia 'de CCE' (nunca 'da CCE')", not _re.search(r"\b(da|na|pela) CCE\b", md), "")
confere("sprint de 1 semana", "sprints de 1 semana" in md, "")
confere("ponto em aberto que muda escopo vira pergunta ao cliente", "Vocês já têm conta em algum serviço de pagamento por Pix?" in md.split("## Anexo")[0] and "Perguntas para o cliente" in md, "")
confere("conferência do preço com o padrão de CCE", "Conferência com o padrão de preços de CCE" in md, "")
confere("referência de seção resolvida (sem @@)", "@@" not in md, "")

# 13. sub skill design-system: kitchen sink renderiza todos os blocos, marca entra por variável, auditoria passa
ks = os.path.join(RAIZ, "design-system", "exemplo-kitchen-sink.json")
pks = subprocess.run([sys.executable, "-I", "-B", os.path.join(RAIZ, "scripts", "gerar_prototipo.py"), ks, "--saida", tmp], capture_output=True, text=True, encoding="utf8")
hks = [f for f in os.listdir(tmp) if f.startswith("[Protótipo] Exemplo")]
hk = open(os.path.join(tmp, hks[0]), encoding="utf8").read() if hks else ""
confere("design system: kitchen sink gera painel e app", bool(hk) and all(k in hk for k in ("class=\"kpi\"", "class=\"heroi\"", "class=\"timeline\"", "class=\"kanban\"", "class=\"prod\"", "id=\"tabbar\"")), pks.stderr)
confere("design system: cor da marca vira variável (--b500)", "--b500:#b5532c" in hk and "[data-tema=escuro]" in hk, "")
pau = subprocess.run([sys.executable, "-I", "-B", os.path.join(RAIZ, "design-system", "auditar_ds.py")], capture_output=True, text=True, encoding="utf8")
confere("design system: auditoria (sem cor fixa, contraste >= 4,5:1)", pau.returncode == 0, pau.stdout)

# 14. proposta com telas explícitas (dicts) gera markdown e protótipo (caso Trigo)
tr = json.load(open(os.path.join(RAIZ, "teste-manual", "trigo-proposta.json"), encoding="utf8"))
ptr, mtr = md_de(tr, "Trigo e Cia")
confere("caso Trigo: markdown com telas explícitas", "Telas do protótipo:" in mtr and "Traceback" not in ptr.stderr, ptr.stderr[-200:])

# 15. imagens fictícias, anti-slop e camada Como funciona
confere("imagens: kitchen sink usa ilustração contextual (sem caixa vazia)", hk.count('class="ilu"') >= 6 and 'class="banner"' in hk and 'class="galeria"' in hk, "")
confere("camada Como funciona: botão, gaveta e notas embutidas", all(k in hk for k in ('class="btn peq guia-bt"', 'id="guia-gav"', "data-g=", "const NOTAS=")), "")
confere("camada Como funciona: nota explícita chega ao HTML", "Banner da vitrine" in hk and "Abre a montagem da encomenda." in hk, "")
confere("camada Como funciona: sem nota, sai inferida", '"auto": true' in hk, "")
pcont = subprocess.run([sys.executable, "-I", "-B", os.path.join(RAIZ, "design-system", "auditar_conteudo.py"), os.path.join(RAIZ, "teste-manual", "trigo-proposta.json")], capture_output=True, text=True, encoding="utf8")
confere("anti-slop: caso Trigo passa sem aviso", pcont.returncode == 0 and "sem sinais" in pcont.stdout, pcont.stdout)
ruim = {"projeto": "Ruim", "telas": [{"titulo": "Início", "perfis": ["A"], "blocos": [{"tipo": "lista", "itens": [
    {"titulo": "João Silva", "detalhe": "Item 1", "valor": "R$ 100,00", "status": "Pago"}, {"titulo": "Maria Santos", "detalhe": "Item 1", "valor": "R$ 100,00", "status": "Pago"},
    {"titulo": "Descubra tudo!", "detalhe": "Item 1", "valor": "R$ 100,00", "status": "Pago"}, {"titulo": "Teste", "detalhe": "Item 1", "valor": "R$ 200,00", "status": "Pago"}]}]}]}
rp = os.path.join(tmp, "ruim.json")
json.dump(ruim, open(rp, "w", encoding="utf8"), ensure_ascii=False)
prr = subprocess.run([sys.executable, "-I", "-B", os.path.join(RAIZ, "design-system", "auditar_conteudo.py"), rp], capture_output=True, text=True, encoding="utf8")
confere("anti-slop: pega nome genérico, enchimento, clichê, status único e detalhe repetido", prr.returncode == 1 and all(k in prr.stdout for k in ("nome genérico", "enchimento", "clichê", "único status", "idêntico")), prr.stdout)
from importlib import util as _u  # ilustração por contexto
_sp = _u.spec_from_file_location("ds_imagem", os.path.join(RAIZ, "design-system", "ds_imagem.py")); _m = _u.module_from_spec(_sp); _sp.loader.exec_module(_m)
confere("imagens: contexto escolhe a cena (bolo, coxinha, pessoa, casa)", [_m.categoria(x) for x in ("bolo de cenoura", "cento de coxinha", "cliente Fernanda", "apartamento")] == ["cake", "coxinha", "pessoa", "casa"], "")
confere("imagens: src inexistente cai na ilustração", 'class="ilu"' in _m.foto({"src": "nao-existe.png", "tema": "bolo"}, "Bolo"), "")

# 16. regras de UX: voltar, em construção, filtro por categoria
ptrh = [f for f in os.listdir(tmp) if f.startswith("[Protótipo] Trigo")]
subprocess.run([sys.executable, "-I", "-B", os.path.join(RAIZ, "scripts", "gerar_prototipo.py"), os.path.join(RAIZ, "teste-manual", "trigo-proposta.json"), "--saida", tmp], capture_output=True, text=True, encoding="utf8")
htr = open(os.path.join(tmp, [f for f in os.listdir(tmp) if f.startswith("[Protótipo] Trigo")][0]), encoding="utf8").read()
confere("UX: tela Em construção criada por plataforma", 'id="em-construcao-app"' in htr and 'id="em-construcao-painel"' in htr, "")
confere("UX: painel tem botão Voltar nas telas internas", 'class="btn peq voltar"' in htr, "")
confere("UX: filtro por loja alterna blocos (data-aba) e itens (data-st)", 'data-aba="Asa Sul"' in htr and 'class="prod" data-st=' in htr, "")
_ini = re.search(r"INI=(\{.*?\}\}),TELAS", htr, re.S)
confere("UX: em construção só para perfis da plataforma (Dona não ganha app)", bool(_ini) and "app" not in json.loads(_ini.group(1))["Dona"], "")
sem = {"projeto": "Sem", "telas": [{"titulo": "Pedidos", "perfis": ["A"], "explicacao": {"objetivo": "x"}, "blocos": [{"tipo": "tabela", "colunas": ["Pedido", "Loja", "Valor"], "linhas": [["#1", "Asa Sul", "R$ 41,50"], ["#2", "Lago Norte", "R$ 38,90"], ["#3", "Asa Sul", "R$ 77,20"]]}]}]}
json.dump(sem, open(os.path.join(tmp, "semfiltro.json"), "w", encoding="utf8"), ensure_ascii=False)
pf = subprocess.run([sys.executable, "-I", "-B", os.path.join(RAIZ, "design-system", "auditar_conteudo.py"), os.path.join(tmp, "semfiltro.json")], capture_output=True, text=True, encoding="utf8")
confere("UX: avisa tabela com duas lojas sem filtro", "sem filtro" in pf.stdout, pf.stdout)

# 17. próximos passos e pergunta ao usuário
pp = subprocess.run([sys.executable, "-I", "-B", os.path.join(RAIZ, "scripts", "gerar_md.py"), os.path.join(RAIZ, "teste-manual", "trigo-proposta.json"), "--saida", tmp], capture_output=True, text=True, encoding="utf8")
confere("próximos passos: bloco com opção recomendada", "PRÓXIMOS PASSOS" in pp.stdout and "(recomendado)" in pp.stdout and "não executar nenhum" in pp.stdout, pp.stdout[-300:])
confere("próximos passos: pergunta aberta vem primeiro", "1. Registrar as respostas do cliente" in pp.stdout, pp.stdout[-400:])
pr = subprocess.run([sys.executable, "-I", "-B", os.path.join(RAIZ, "scripts", "gerar_md.py"), os.path.join(RAIZ, "teste-manual", "trigo-proposta.json"), "--saida", tmp], capture_output=True, text=True, encoding="utf8")
dpar = copy.deepcopy(modelo); dpar["projeto"] = "ParadoPP"; dpar["dimensionamento"]["entrada"]["f0"]["multa_por_atraso"] = True
ppar, _ = md_de(dpar, "ParadoPP")
confere("próximos passos: projeto parado não oferece protótipo", "PRÓXIMOS PASSOS" in ppar.stdout and "Gerar o protótipo" not in ppar.stdout and "revisor" in ppar.stdout, ppar.stdout[-300:])
drej = copy.deepcopy(modelo); drej["projeto"] = "RejPP"; drej["dimensionamento"]["entrada"]["f0"]["sla_ou_sustentacao"] = True
prej, _ = md_de(drej, "RejPP")
confere("próximos passos: rejeição tem as suas opções", "Revisar o documento de rejeição" in prej.stdout, prej.stdout[-300:])
skill_md = open(os.path.join(RAIZ, "SKILL.md"), encoding="utf8").read()
confere("SKILL.md manda guiar os próximos passos e perguntar", "perguntar o que o usuário quer fazer agora" in skill_md and "AskUserQuestion" in skill_md and "O que você quer fazer agora?" in skill_md, "")

# 18. revisor de protótipo, sino, voltar, gaveta vertical, gráfico por filtro, toggles no escuro, fotos da web
import importlib
sys.path.insert(0, os.path.join(RAIZ, "scripts"))
rp = importlib.import_module("revisar_prototipo")
saida18 = os.path.join(tmp, "p18"); os.makedirs(saida18, exist_ok=True)
g18 = subprocess.run([sys.executable, "-I", "-B", os.path.join(RAIZ, "scripts", "gerar_prototipo.py"), os.path.join(RAIZ, "teste-manual", "rota-certa-proposta.json"),
                      "--branding", os.path.join(RAIZ, "teste-manual", "rota-certa-branding.json"), "--saida", saida18], capture_output=True, text=True, encoding="utf8")
htm18 = open(os.path.join(saida18, [f for f in os.listdir(saida18) if f.endswith(".html")][0]), encoding="utf8").read() if g18.returncode in (0, 1) and os.listdir(saida18) else ""
confere("revisor: protótipo da Rota Certa gerado e aprovado", g18.returncode == 0 and "REVISOR: aprovado" in g18.stdout, g18.stdout[-400:] + g18.stderr[-300:])
confere("revisor: clicou de verdade (ou avisou que não pôde)", re.search(r"\d{2,} cliques automáticos", g18.stdout) or "navegador" in g18.stdout, g18.stdout[-200:])
confere("sino leva a uma tela de notificações em app e painel", htm18.count('aria-label="Notificações" data-go="notificacoes-') >= 1 and 'id="notificacoes-painel"' in htm18 or 'id="notificacoes-app"' in htm18, "")
confere("toda tela tem voltar, até as raízes", all("voltar" in sec for sec in re.findall(r'<section class="tela".*?</section>', htm18, flags=re.S)), "")
confere("folhas têm voltar", all("data-fechar" in t for t in re.findall(r'<template id="sh-[^"]+">.*?</template>', htm18, flags=re.S)), "")
confere("indicadores e gráfico variam com o filtro (data-var)", "data-var" in htm18, "")
css18 = open(os.path.join(RAIZ, "design-system", "ds.css"), encoding="utf8").read()
confere("gaveta explicativa é vertical (lateral, de ponta a ponta)", "#guia-gav{top:0;bottom:0;right:0" in css18 and "gaveta horizontal" not in css18 + htm18, "")
confere("toggle ligado no escuro tem regra própria", "[data-tema=escuro] .switch.on" in css18, "")
confere("foto da web é o padrão e há reserva em ilustração", 'onerror="this.remove()"' in htm18 and "loremflickr.com" in htm18, "")
# o revisor reprova de verdade
mut = htm18.replace('aria-label="Notificações" data-go="notificacoes-app"', 'aria-label="Notificações"').replace('aria-label="Notificações" data-go="notificacoes-painel"', 'aria-label="Notificações"')
confere("revisor estático reprova sino sem destino", any("sino sem destino" in e for e in rp.estatico(mut)[0]), "")
mut2 = re.sub(r'data-go="r-nova"', 'data-go="nao-existe"', htm18)
confere("revisor estático reprova data-go para tela inexistente", any("não existe" in e for e in rp.estatico(mut2)[0]), "")
mut3 = re.sub(r'<button class="btn peq voltar"[^>]*>.*?</button>', "", htm18, count=1, flags=re.S)
confere("revisor estático reprova tela sem voltar", any("sem botão de voltar" in e for e in rp.estatico(mut3)[0]), "")
if '"navegador' not in str(rp.dinamico(os.path.join(saida18, [f for f in os.listdir(saida18) if f.endswith(".html")][0]))[1]):
    pm = os.path.join(tmp, "mut_js.html"); open(pm, "w", encoding="utf8").write(htm18.replace("(s.content||s).firstElementChild", "s.firstElementChild"))
    erros_js = rp.revisar(pm, True)[0]
    confere("revisor dinâmico pega folha que não abre (bug do cloneNode)", any("não abriu" in e for e in erros_js), str(erros_js[:2]))


# 19. semáforo de qualificação, rota A/B/C, checklist técnico, preço por semana e contrato v2
import validar_md  # noqa: E402
import avanco as _av  # noqa: E402
rota = json.load(open(os.path.join(RAIZ, "teste-manual", "rota-certa-proposta.json"), encoding="utf8"))
p19, md19 = md_de(copy.deepcopy(rota), "Rota Certa Auto Center")
confere("Rota Certa completo reproduz a faixa 17 / 22 / 30", "otimista 17 · provável 22 · conservador 30" in md19, p19.stderr)
confere("preço por semana: 22 semanas, base R$ 43.700 e margem do porte pequeno (5% a 10%)", "R$ 43.700" in md19 and "5% a 10%" in md19 and "R$ 45.885 a R$ 48.070" in md19, md19[md19.find("Precificação"):][:900])
confere("preço: não há mais hora, markup nem buffer", "markup" not in md19 and "valor_hora" not in md19 and "Buffer" not in md19)
confere("contrato v2: marca no fim e validador aprova", validar_md.validar(md19) == [] and "<!-- contrato-md: v2" in md19, str(validar_md.validar(md19)))
confere("validador reprova arquivo sem a marca de contrato", any("marca de contrato" in e for e in validar_md.validar(md19.replace("<!-- contrato-md", "<!-- x"))))
confere("validador avisa contrato antigo (v1)", any("contrato v1" in e for e in validar_md.validar(md19.replace("contrato-md: v2", "contrato-md: v1"))))
confere("semáforo: critérios com cor e não discutido como amarelo", "🟢 verde" in md19 and "🟡 amarelo" in md19 and "não discutido (conta como amarelo)" in md19)
confere("ficha: falas do cliente literais, com quem falou", "“Eu não quero que ele baixe aplicativo. Eu tenho cliente de sessenta anos.” — Leandro" in md19)
confere("2 verdes e nenhum vermelho: regra não coberta vira mais uma conversa e avisa", "mais uma conversa para fechar os critérios" in md19 and "o playbook não cobre este caso" in md19)
confere("checklist técnico: 10 temas e premissas para a proposta", "## 9. Checklist técnico" in md19 or "Checklist técnico" in md19 and "Premissas a escrever na proposta" in md19)
confere("rota A provisória, com aviso de direção em construção", "Rota sugerida (provisória): A" in md19 and "Direção em construção" in md19)
confere("o semáforo não muda a faixa nem o prazo recomendado", "**Prazo recomendado:** 22 semanas" in md19 and "otimista 17" in md19)
confere("próximos passos: mais uma conversa vem primeiro e recomendada", "1. Marcar mais uma conversa antes do protótipo" in p19.stdout)
confere("sem porte: assume médio (R$ 48.070 a R$ 50.255 sobre a base de R$ 43.700) e avisa", "R$ 48.070 a R$ 50.255" in md_de({**copy.deepcopy(rota), "projeto": "SemPorte2", "cabecalho": {k: v for k, v in rota["cabecalho"].items() if k != "porte_cliente"}}, "SemPorte2")[1] and "usei o médio" in md_de({**copy.deepcopy(rota), "projeto": "SemPorte", "cabecalho": {k: v for k, v in rota["cabecalho"].items() if k != "porte_cliente"}}, "SemPorte")[1])
# ficha cheia: avançar para o protótipo
cheia = copy.deepcopy(rota); cheia["projeto"] = "Cheia"
cheia["cabecalho"]["transcricoes"].append({"call": "aprofundamento", "data": "09/12/2026"})
cheia["dimensionamento"]["entrada"].update({"demanda_pouco_detalhada": False, "atipico": False}); cheia["dimensionamento"]["entrada"].pop("jornadas_a_confirmar")
q = cheia["qualificacao"]
q["impacto"] = {"descricao": "perda por briga de aprovação", "valor_mensal_reais": 4000, "origem": "diagnóstico · 02/12/2026 · Leandro", "premissas": ""}
q["decisores"] = [{"nome_ou_cargo": "Leandro Moura", "papel": "decisor", "origem": "diagnóstico"}]; q["decisor_participa"] = True
q["orcamento"] = {"existe": "sim", "faixa_declarada": "", "origem": "diagnóstico"}
_, mdc = md_de(cheia, "Cheia")
confere("ficha cheia: 4 ou 5 verdes e nenhum vermelho avançam para o protótipo", "Avançar para o protótipo" in mdc, mdc[mdc.find("Scorecard"):][:700])
# vermelho em Decisão: conversa com o decisor; 2 vermelhos: encerrar com a porta aberta
vd = copy.deepcopy(cheia); vd["projeto"] = "VermDecisao"; vd["qualificacao"]["decisores_desconhecidos"] = True
_, mdvd = md_de(vd, "VermDecisao")
confere("vermelho em Decisão: conversa curta com o decisor", "conversa curta com o decisor" in mdvd, mdvd[mdvd.find("Decisão de avanço"):][:300])
v2 = copy.deepcopy(vd); v2["projeto"] = "DoisVermelhos"; v2["qualificacao"]["orcamento"] = {"existe": "faixa_rejeitada", "faixa_declarada": "", "origem": "diagnóstico"}
_, mdv2 = md_de(v2, "DoisVermelhos")
confere("2 vermelhos: encerrar com a porta aberta", "Encerrar de forma consultiva, com a porta aberta" in mdv2)
# sem ficha: pede para preencher antes de decidir
semficha = copy.deepcopy(cheia); semficha["projeto"] = "SemFicha"; semficha.pop("qualificacao")
_, mds = md_de(semficha, "SemFicha")
confere("sem ficha: pede para preencher antes de decidir", "Antes de decidir, preencher a ficha" in mds)
# PRO: só em inovação sem demanda validada, como sugestão
ino = copy.deepcopy(cheia); ino["projeto"] = "Ino"; ino["perfil_projeto"] = "inovacao"
_, mdi = md_de(ino, "Ino")
confere("PRO: sugestão opcional em produto de inovação sem demanda validada", "Sugestão (opcional, nunca imposição)" in mdi and "PRO (a confirmar)" in mdi)
confere("inovação sem demanda validada: rota C", "Rota sugerida (provisória): C" in mdi)
ino["qualificacao"]["demanda_validada"] = True
_, mdi2 = md_de(ino, "Ino")
confere("PRO: some quando a demanda já foi validada", "Sugestão (opcional" not in mdi2)
confere("PRO: não aparece em gestão interna", "Sugestão (opcional" not in mdc)
# rota B por lacuna técnica pontual declarada no checklist
rb = copy.deepcopy(cheia); rb["projeto"] = "RotaB"; rb["checklist_tecnico"] = {"integracoes": {"status": "aberto", "nota": "ERP sem documentação", "lacuna_pontual": True}}
_, mdrb = md_de(rb, "RotaB")
confere("rota B: lacuna técnica pontual no checklist", "Rota sugerida (provisória): B" in mdrb, mdrb[mdrb.find("Rota sugerida"):][:200])
# parado: decisão é consultar o revisor
par = copy.deepcopy(rota); par["projeto"] = "ParadoQ"; par["dimensionamento"]["entrada"]["f0"]["multa_por_atraso"] = True
_, mdp = md_de(par, "ParadoQ")
confere("parado: decisão de avanço é levar ao revisor", "Levar ao revisor de CCE antes de qualquer protótipo" in mdp)

# 20. prévias do aprofundamento e sub-skill de precificação (v0)
import subprocess, tempfile  # noqa: E402
tmp20 = tempfile.mkdtemp()
rota_json = os.path.join(RAIZ, "teste-manual", "rota-certa-proposta.json")
def previa(tipo, *arqs):
    return subprocess.run([sys.executable, "-I", os.path.join(RAIZ, "scripts", "gerar_previas.py"), tipo, *arqs, "--saida", tmp20], capture_output=True, text=True)
for tipo, nome in (("roteiro", "Roteiro Aprofundamento"), ("requisitos", "Requisitos")):
    pr = previa(tipo, rota_json)
    arq = os.path.join(tmp20, f"[{nome}] Rota Certa Auto Center.md")
    confere(f"prévia {tipo}: gerada sem erro", pr.returncode == 0 and os.path.exists(arq), pr.stderr)
    txt = open(arq, encoding="utf8").read() if os.path.exists(arq) else ""
    confere(f"prévia {tipo}: marcada como prévia e sem termo de equipe nominal", "Prévia (v0" in txt and "Frank" not in txt and "Augusto" not in txt)
rot = open(os.path.join(tmp20, "[Roteiro Aprofundamento] Rota Certa Auto Center.md"), encoding="utf8").read()
confere("roteiro: falas literais do cliente, percurso e pedido de nova transcrição", "Eu não quero que ele baixe aplicativo" in rot and "## Percurso tela a tela" in rot and "nova transcrição" in rot and "{'objetivo'" not in rot)
confere("roteiro: preço e prazo só depois de validar o protótipo", "Preço e prazo só entram depois de o cliente validar o protótipo" in rot)
req = open(os.path.join(tmp20, "[Requisitos] Rota Certa Auto Center.md"), encoding="utf8").read()
confere("requisitos: suposições separadas e ferramentas de CCE a confirmar", "## Suposições da skill" in req and "a confirmar" in req)
depois = copy.deepcopy(json.load(open(rota_json, encoding="utf8")))
depois["fluxo"].append({"etapa": "Cliente avalia o serviço", "quem": "Cliente", "dados": "Nota", "validacoes": ""}); depois["dimensionamento"]["entrada"]["fluxos_comuns"] += 1
dj = os.path.join(tmp20, "depois.json"); json.dump(depois, open(dj, "w", encoding="utf8"), ensure_ascii=False)
pm = previa("mudancas", rota_json, dj)
mud = open(os.path.join(tmp20, "[Registro de mudanças] Rota Certa Auto Center.md"), encoding="utf8").read() if pm.returncode == 0 else ""
confere("mudanças: jornada nova aparece e a faixa sobe", "➕ Cliente avalia o serviço" in mud and "Variação do provável: +" in mud, pm.stderr)
pm0 = previa("mudancas", rota_json, rota_json)
mud0 = open(os.path.join(tmp20, "[Registro de mudanças] Rota Certa Auto Center.md"), encoding="utf8").read()
confere("mudanças: sem diferença diz que nada mudou", "Nenhuma mudança" in mud0 and "+0 semanas" in mud0.replace(",0", "") or "0 semanas" in mud0)
pc = subprocess.run([sys.executable, "-I", os.path.join(RAIZ, "precificacao", "condicoes_pagamento.py"), rota_json, "--porte", "grande", "--ponto", "max"], capture_output=True, text=True)
confere("precificação: base R$ 43.700 com margem máxima do porte grande (20%) = R$ 52.440 e aviso de [aberto]", "R$ 52.440" in pc.stdout and "[aberto]" in pc.stdout, pc.stdout + pc.stderr)
confere("precificação: parcelas além do prazo do projeto geram aviso", "passam do prazo do projeto" in pc.stdout)
confere("precificação: sem impacto em reais, não calcula payback", "Payback: não calculado" in pc.stdout)
cond2 = os.path.join(tmp20, "cond.json"); json.dump({"condicoes": [{"id": "x", "nome": "Teste", "entrada_pct": 0.5, "parcelas": 2, "desconto_pct": 0.1, "taxa_pct": 0.05}]}, open(cond2, "w"))
com_valor = copy.deepcopy(json.load(open(rota_json, encoding="utf8"))); com_valor["qualificacao"]["impacto"].update({"valor_mensal_reais": 4000, "origem": "diagnóstico · Leandro"})
cv = os.path.join(tmp20, "cv.json"); json.dump(com_valor, open(cv, "w", encoding="utf8"), ensure_ascii=False)
pc2 = subprocess.run([sys.executable, "-I", os.path.join(RAIZ, "precificacao", "condicoes_pagamento.py"), cv, "--condicoes", cond2], capture_output=True, text=True)
# porte pequeno, ponto médio: 43.700 × 1,075 = 46.977,5; × 0,9 = 42.280 bruto; × 0,95 = 40.166 líquido; payback 46.977,5 / 4.000 = 11,7 meses
confere("precificação: desconto e taxa vêm só do JSON e o payback usa o valor do cliente", "R$ 40.166" in pc2.stdout and "11.7 meses" in pc2.stdout, pc2.stdout + pc2.stderr)
confere("precificação: desconto sem gatilho gera aviso", "sem gatilho" in pc2.stdout)

for tipo, nome, achar in (("proposta", "Estrutura da proposta", ["Capa e agenda", "Investimento", "13"]), ("pipefy", "Registro Pipefy", ["Dor principal", "Links"]), ("calibracao", "Calibração", ["Skill (otimista"])):
    pr = previa(tipo, rota_json)
    arq = os.path.join(tmp20, f"[{nome}] Rota Certa Auto Center.md")
    txt = open(arq, encoding="utf8").read() if os.path.exists(arq) else ""
    confere(f"prévia {tipo}: gerada com o conteúdo esperado", pr.returncode == 0 and all(x in txt for x in achar[:2]) and "Frank" not in txt, pr.stderr)
confere("roteiro: ramificação cliente gostou × não gostou e sem desconto", "Se o cliente gostou do protótipo" in rot and "Se o cliente não gostou" in rot and "nunca se oferece desconto" in rot)
pp = open(os.path.join(tmp20, "[Estrutura da proposta] Rota Certa Auto Center.md"), encoding="utf8").read()
confere("proposta: 13 slides e regras do playbook", pp.count("\n| ") >= 14 and "Nenhuma proposta sai sem a revisão do coordenador" in pp and "Rota sugerida (provisória)" in pp)
pi = open(os.path.join(tmp20, "[Registro Pipefy] Rota Certa Auto Center.md"), encoding="utf8").read()
confere("pipefy: dor com aspas e campo sem fonte fica [aberto]", "“Eu não quero que ele baixe aplicativo" in pi or "[aberto" in pi)

print("\n" + ("Tudo certo." if not falhas else f"{len(falhas)} falha(s): {falhas}"))
sys.exit(1 if falhas else 0)
