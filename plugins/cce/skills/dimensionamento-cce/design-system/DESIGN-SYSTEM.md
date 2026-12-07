
# Design system de protótipos de CCE

Um único conjunto de componentes (`ds.css`, `ds.js`, `ds_render.py`) e um gerador de variáveis (`tokens.py`). **Nada de cor de marca fica fixo no CSS**: o branding do cliente entra por variáveis, e o mesmo visual serve qualquer cliente. É chamado por `scripts/gerar_prototipo.py`.

## Como a marca entra
`tokens.py` recebe `{cor_primaria, cor_secundaria, fonte, raio, tema}` (saída de `extrair_branding.py`) e gera:
- **Escala da marca** `--b50` a `--b900` (a cor do cliente é `--b500`); `--on-b` é o texto sobre ela, escolhido por contraste (mínimo 4,5:1).
- **Neutros com a matiz da marca** (fundo, superfícies, linhas, textos), em tema **claro** e **escuro**; o botão de lua alterna. `tema: "escuro"` no branding abre no escuro.
- **Raio** (`reto`, `suave`, `redondo`), **fonte** (a do cliente, com reserva de sistema) e semânticos de status (verde, âmbar, vermelho).
- Marca escura demais no tema escuro: usa um tom mais claro automaticamente.
Sem branding, usa uma paleta neutra azul e o protótipo avisa.

## Princípios (o que faz parecer app tech e não slide)
1. **Dados reais, densidade de produto.** Valores, nomes, status e datas do negócio do cliente. Nunca "Item 1".
2. **Hierarquia por tipografia e espaço**, não por caixas coloridas: título grande, rótulo pequeno em cinza, números com algarismos tabulares.
3. **Cor da marca com disciplina:** só em ação principal, item ativo, destaque de gráfico e hero. O resto é neutro.
4. **Todo componente tem estados:** hover, ativo, foco, vazio e sucesso. Status sempre como etiqueta com ponto (verde, âmbar, vermelho).
5. **Duas casas, um sistema:** painel web (menu lateral, busca, indicadores com minigráfico, tabela com busca e filtros, kanban) e app (barra de status, título grande, hero, atalhos, abas flutuantes, botão principal fixo, sheet de confirmação, tela de sucesso).
6. **Nada de cor solta:** `auditar_ds.py` falha se aparecer cor fixa de marca ou contraste abaixo de 4,5:1.

## Blocos disponíveis (`telas[].blocos[].tipo`)
Painel e app: `texto`, `secao`, `cartoes`/`kpis` (`titulo, valor, delta, bom, serie, detalhe, destino`), `grafico` (`tipo_grafico: barras|linha, rotulos, serie, destaque`), `abas` (filtra a lista abaixo), `lista` (`titulo, detalhe, valor, status, icone ou imagem, destino`; `busca: true`), `tabela` (`colunas, linhas, filtros, busca, destino_linha`; coluna "Status" vira etiqueta e filtro), `kanban`, `grade` (produtos: `titulo, detalhe, valor, etiqueta, destino, imagem`), `timeline` (`estado: feito|atual|pendente`), `perfil`, `opcoes` (com `ligado` vira interruptor), `vazio`, `sucesso`, `resultado`, `formulario`, `sheet` (`id, titulo, texto, acoes`; aberto por `acoes[].sheet` do formulário), além de `heroi` (`titulo, valor, detalhe, acoes, imagem`), `imagem` (banner: `titulo, detalhe, imagem, destino`), `galeria` (`itens`: imagens) e `atalhos` (`itens: rotulo, icone, destino`).
Campos da tela: `id, titulo, perfis, plataforma (app|painel), subtitulo, acoes (só painel), passo/de, icone, menu:false (tela fora do menu), pai (aba que fica ativa)`. Uma tela chamada "Início" vira a home do perfil.
Ícones: `home lista sacola usuario grafico cartao sino grade loja agenda ajustes entrega busca mais filtro baixar relogio pin telefone estrela coracao lixeira editar sol lua tendencia carteira pacote grupo escudo raio chat copiar link imagem qr` (escolhidos também pelo título).

## Ao escrever as telas
- App para quem usa o sistema no celular (cliente final, entregador); painel para quem opera (atendente, gestor). Perfil com os dois ganha o seletor Web/Mobile.
- Cada funcionalidade do MVP tem tela; botões levam à tela seguinte (`destino`). Telas de fluxo (checkout, agendamento) usam `passo/de`, um botão principal e um `sheet` de confirmação.
- Home do app: `heroi` + `atalhos` + lista. Home do painel: 3 a 4 `kpis` com `serie`, `grafico`, depois tabela ou kanban.
- Teste do design system: `python3 -I -B scripts/gerar_prototipo.py design-system/exemplo-kitchen-sink.json --saida /tmp` (usa todos os blocos) e `python3 -I -B design-system/auditar_ds.py`.

## Referências usadas no desenho
`anthropics/knowledge-work-plugins` (design-system: tokens, estados, auditoria de valores fixos), `anthropics/skills` frontend-design (ponto de vista estético, evitar o genérico) e a ideia de "kitchen sink" (uma página com todos os componentes para provar o sistema).

## Imagens: nunca deixar a tela sem imagem
Quando o cliente não mandou fotos, **a skill adiciona imagens fictícias de acordo com o contexto do negócio**; nunca caixa cinza, nunca ícone no lugar de foto, nunca bloco só com a inicial.
1. Em todo item de catálogo, banner, herói de fundo e miniatura de lista, declarar `imagem: {"tema": "bolo de cenoura com cobertura de brigadeiro", "busca": "carrot,cake"}`. `tema` descreve o objeto específico do cliente (não "produto"); `busca` são 1 a 3 palavras-chave em inglês.
2. **Fotos da web, para ficar realista.** Se a sessão tem busca de imagens ou navegador, buscar a foto certa para cada item (carro, peça, prato, fachada), salvar numa pasta e passar em `imagem.src` com `--pasta-imagens`; guardar a origem no `alt` e dizer ao gerente que são ilustrativas e sem licença verificada. Sem isso, o gerador busca sozinho por `busca` (palavras em inglês bem específicas: "brake,pads", não "car"); o `ds_imagem.busca_auto` completa a busca quando falta. Foto da web nunca é rosto de pessoa real identificável.
3. Ordem de uso (`ds_imagem.py`): `imagem.src` do cliente (arquivo da `--pasta-imagens` ou URL) → **foto da web por palavra-chave em inglês (padrão; `--sem-fotos-online` desliga)**, que some se não carregar → **ilustração fictícia por contexto** (offline, nas cores da marca). Sem nenhuma das duas, o sistema ainda gera a ilustração pelo título, mas o auditor avisa.
4. Foto de herói só quando for foto de verdade (`src` ou foto da web); ilustração não vai de fundo de herói.
5. Imagem fictícia é sempre **[inferido]**: dizer ao gerente que é ilustrativa e pedir as fotos reais (pergunta ao cliente). Pessoas: retrato fictício genérico, nunca rosto de gente real nem logotipo inventado de marca existente.
6. Logo do cliente: só a que veio do branding. Sem logo, usar a inicial do nome (já é o comportamento), sem inventar símbolo.

## Anti-slop: o que denuncia "feito por IA" e como evitar
Rodar `python -I -B design-system/auditar_conteudo.py proposta.json` antes de entregar (o gerador também avisa em `ANTI-SLOP`). Bloqueia: emoji, texto de enchimento, nome genérico. Avisa: o resto.
**Conteúdo**
- Dado do negócio, com vocabulário do cliente. Nunca "Item 1", "Produto A", "Lorem", "Exemplo", "João Silva", "Maria Santos". Nomes plausíveis da região e do porte (Fernanda Alves, Paulo Mendes), com variedade de sobrenome e de idade.
- Números quebrados e desiguais: R$ 94,50 e R$ 108,90, não R$ 100,00; 47%, não 50%; 142 encomendas, não 100. Séries com altos e baixos (um sábado forte, uma terça fraca), não rampa perfeita.
- Variedade de estado: lista de 4+ itens mistura status (pago, pendente, atrasado, cancelado). Datas e horas diferentes entre linhas. Nunca todas as linhas iguais.
- Moeda e formato brasileiros: R$ 1.240,00, "sáb 14h", "há 12 min", telefone (61) 9xxxx-xxxx, #2041.
- Texto de produto, não de marketing: nada de "Bem-vindo(a)!", "Descubra", "Transforme", "Tudo em um só lugar", "Experiência única". Botão é verbo curto do que acontece ("Pagar sinal", "Confirmar encomenda"). No máximo uma exclamação por tela, e de preferência nenhuma.
- Interface em português; termo em inglês só se o cliente usa.
**Visual**
- Sem emoji como ícone; ícone só do sistema, em traço único, e **foto onde houver coisa para mostrar** (produto, pessoa, lugar).
- Sem gradiente decorativo, brilho, vidro e sombra colorida em cartão e herói; herói é cor chapada da marca ou foto com escurecido. (A única transparência do sistema é a camada Como funciona, que é ferramenta.)
- Sem "três cartões iguais com ícone em círculo" como estrutura padrão: variar o peso (um indicador grande, dois menores), e priorizar tabela, lista ou gráfico reais.
- Sem tudo centralizado, sem tudo arredondado ao máximo, sem sombra em tudo: cartão com borda fina, sombra só no que flutua (aba, sheet).
- Cor da marca só em ação, item ativo e destaque de gráfico. Se a marca é discreta, o protótipo é discreto.
- Densidade de produto: tela com informação suficiente para trabalhar (filtros, status, data, responsável), não só título e botão.
- Estados reais: vazio, carregando, erro e sucesso onde o fluxo tem.

## Camada "Como funciona" (obrigatória em todo protótipo)
Todo protótipo tem o botão **Como funciona** no topo. Ao ligar: marcadores numerados nos elementos da tela, balão por elemento (clique nele ou use Anterior/Próximo) e uma **gaveta vertical** (painel lateral, de ponta a ponta) com a explicação geral da tela. É translúcida, no mesmo desenho do sistema, e bloqueia a navegação enquanto está ligada (o menu continua funcionando para trocar de tela).
A skill **escreve as notas**; o que faltar sai automático e marcado **Inferido · a confirmar**. Nota automática só diz para onde leva e quem vê, nunca inventa regra.
- Por tela, `explicacao`: `objetivo` (1 frase), `regras` (lista), `dados` (de onde vem cada informação), `permissoes` (quem vê e quem não), `nao_pode` (o que a tela não permite), `quem`.
- Por bloco, `nota`: `titulo`, `clique` (o que acontece ao clicar), `origem` (de onde vem a informação), `regras`, `permissao`, `nao_pode`. Também em `itens[].nota` (lista, grade, atalhos, kanban) e `acoes[].nota` (botões).
- Escrever em linguagem simples (o comercial lê): "a atendente confirma", não "endpoint de confirmação". Regra de negócio só se saiu da transcrição; senão marcar `[aberto]` no texto ("a confirmar com o cliente") e levar para as perguntas ao cliente.
- Cobrir toda tela, e em cada tela: o que cada botão faz, de onde vem cada número, quem vê e o que não pode ser feito.

## Regras de UX/UI (valem em todo protótipo)
1. **Sempre um botão de voltar, sem exceção.** Toda tela tem "Voltar", inclusive as raízes do menu (nelas volta para a escolha de perfil), as folhas e janelas, e as telas "Em construção" e "Notificações" (no app, na barra superior; no painel, acima do título). Sheets e janelas têm "Fechar". O gerador já coloca; ao escrever as telas, marcar `menu: false` e `pai` nas telas internas para elas não virarem item de menu.
2. **Todo botão clicável leva a algum lugar.** Botão, atalho, item de lista com seta e botão do herói têm `destino`, `sheet` ou `mensagem`. Sem nenhum dos três, o gerador leva a **"Em construção"** (tela criada automaticamente, uma por plataforma, com voltar). Preferir tela real; "Em construção" é para o que o cliente ainda não detalhou, e vale ser listado como [aberto].
3. **Seções dentro de uma página são responsivas.** Indicadores, grade, kanban, tabela, formulário e barra de filtros se reorganizam em tablet e celular (sem rolagem horizontal da página; tabela e kanban rolam dentro do próprio bloco). Testar a 390 px e a 820 px antes de entregar.
4. **Mais de uma categoria, filtro.** Se a tela mistura lojas, unidades, categorias, turmas ou equipes (ex.: Asa Sul e Lago Norte), incluir filtro: bloco `abas` antes do conteúdo, `filtros` na tabela, `categoria` nos itens de lista e grade. Para trocar números por categoria (indicadores e gráfico por loja), repetir o bloco com `aba: ["Asa Sul"]` (e `aba: ["Todas as lojas"]` no geral); o bloco só aparece na aba escolhida.
5. O `auditar_conteudo.py` avisa quando falta filtro (tabela com mais de uma loja ou categoria, lista ou grade com mais de uma `categoria`).
6. **O sino (alerta) leva a uma tela de notificações.** O gerador cria "Notificações" por plataforma com avisos de exemplo marcados "a confirmar"; se o briefing já tem uma tela chamada Notificações, Avisos ou Alertas, o sino vai para ela. Nenhum ícone de ação fica sem destino.
7. **Dashboard reage a seleções e filtros, gráficos inclusive.** Toda tela com `abas` ou filtros troca também indicadores (`kpis`) e gráficos ao selecionar. Para dados que o cliente informou, `por_filtro: {"Asa Sul": {"serie": [...]}}` no bloco; sem isso o gerador varia os números de forma fictícia e estável. Bloco com `aba` já é específico daquela aba e não varia.
8. **Toggles com on e off bem distintos nos dois temas.** No escuro, off é cinza apagado com botão cinza; on é cor de marca viva com botão branco. O revisor mede o contraste (mínimo 2,2:1).
9. **A cor secundária da marca aparece** (acento: ponto do sino, botão do herói, etapas, marcador de seção), não só a primária.

## Revisor automático (obrigatório antes de entregar)
`scripts/revisar_prototipo.py` roda sozinho dentro do `gerar_prototipo.py` (`--sem-revisor` só para depuração). Abre o HTML num navegador e clica em tudo, em cada perfil, no painel e no celular: erro de JavaScript (como "Cannot read properties of null"), tela sem voltar, botão sem efeito, folha que não abre, sino sem destino, gráfico que não reage ao filtro, toggle apagado no escuro e rolagem horizontal no celular. Reprovado = corrigir e gerar de novo; **não entregar protótipo reprovado**. No chat, só dizer que o protótipo foi testado clicando se a saída trouxe `REVISOR: aprovado` com o número de cliques; sem navegador, a saída avisa e o chat diz que **não foi testado clicando**.
