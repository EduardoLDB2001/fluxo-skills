# Alterações

## 2026-12-08.1 (semáforo de qualificação, rota A/B/C, checklist técnico, preço por semana)
- **Semáforo de qualificação** no lugar do score 0 a 100: cada critério da ficha é verde, amarelo ou vermelho ("não discutido" é amarelo). Regra: 4 ou 5 verdes sem vermelho avançam; vermelho em Decisão ou Investimento pede mais uma conversa curta; 2 ou mais vermelhos encerram com a porta aberta. Casos não cobertos viram "mais uma conversa" com aviso.
- **Rota A, B ou C** sugerida (provisória; decisão final do gerente com o coordenador) e **checklist técnico de 10 temas** pré-preenchido; tema em aberto vira premissa da proposta. Novos campos opcionais na ficha e `checklist_tecnico` no JSON.
- **Preço por semana:** R$ 2.300 na semana cheia (desenvolvimento) e R$ 1.150 na tranquila (imersão, setup, teste, deploy, publicação); sem hora, markup nem buffer. **Margem por porte do cliente** (`cabecalho.porte_cliente`): pequeno 5 a 10%, médio 10 a 15%, grande até 20%. Sem porte claro, vale o médio (assumido e avisado); a skill tenta extrair da transcrição e pergunta ao usuário.
- **Condições de pagamento:** avisos do playbook (parcelas dentro do prazo, desconto só com gatilho); `--porte` e `--ponto` no lugar de `--margem`.
- **Contrato do markdown v2** (seções novas e renomeadas); `validar_md.py` e `contrato-md.md` atualizados.
- Segundo encontro renomeado para **Aprofundamento** em toda a skill. Stack provisória: React, Nest e PostgreSQL.
- Removidos `seguranca.py` e `seguranca.json`. Corrigido o teste de bordas: as seções 19 e 20 estavam depois de um `sys.exit` e não rodavam.

## 2026-12-07.1 (qualificação, segurança do dimensionamento, contrato do markdown e prévias)
- **Ficha de qualificação** (`qualificacao` no JSON): problema, impacto em números, prioridade e evento crítico, decisores e orçamento, cada um claro, parcial ou não discutido, com as falas literais do cliente. Aparece no markdown e vira perguntas para a próxima reunião.
- **Score de segurança do dimensionamento** (0 a 100; pesos, faixas e margens **provisórios** em `scripts/seguranca.json`): sugere margem de prazo e de preço, indica reunião extra de diagnóstico e dá a **decisão de avanço** (protótipo, nova reunião, completar a ficha, revisor). Nunca muda a faixa da régua nem aplica a margem sozinho.
- **Sugestão de discovery com PRO (a confirmar)** só para produto de inovação sem demanda validada; opcional, nunca imposição.
- **Contrato do markdown v1** (`contrato-md.md`, `scripts/validar_md.py`, marca no rodapé) e convenção de nomes de arquivo.
- `terminologia.md`: Diagnóstico, Aprofundamento, gerente comercial e demais termos de CCE e Fluxo.
- **Higiene de confidencialidade** (`scripts/higiene.py`, termos e trechos conferidos por hash; roda nos testes).
- **Prévias** (`previa-aprofundamento.md`, `scripts/gerar_previas.py`): roteiro do Aprofundamento, requisitos técnicos e registro de mudanças antes × depois.
- **Sub-skill `precificacao/`** (prévia): condições de pagamento e payback, com valores de exemplo marcados como [aberto].
- Revisor de protótipo estável: corrigida a corrida entre o clique e a navegação atrasada (`ds.js`).
- Novas skills irmãs no plugin: `preparar-diagnostico` e `revisar-diagnostico`.

## 2026-12-04.2 (feedback do Eduardo sobre o design system e o protótipo, e revisão do round 2 da Rota Certa)
- **Revisor automático de protótipo** (`scripts/revisar_prototipo.py`, roda dentro do `gerar_prototipo.py`): abre o HTML num navegador e clica em tudo, em cada perfil, no painel e no celular. Pega erro de JavaScript (o `cloneNode` de null vinha de folha em `<template>` lida errado), botão sem efeito, folha que não abre, tela sem voltar, sino sem destino, gráfico que não reage ao filtro, toggle apagado no escuro, rolagem horizontal no celular. Reprovado não se entrega; sem navegador, avisa e o chat não diz "testado".
- Sino (alerta) leva a uma tela "Notificações" (criada por plataforma, ou a tela de Avisos do briefing). Voltar em toda tela, inclusive raízes (voltam à escolha de perfil) e folhas.
- Gaveta explicativa agora é **vertical** (painel lateral de ponta a ponta; embaixo, em tela estreita).
- Gráficos e indicadores reagem às abas e filtros da tela (`por_filtro` ou variação fictícia estável).
- Toggles com on e off bem distintos no escuro; marca muito escura clareia no escuro; cor secundária da marca (acento) aparece em destaque de gráfico, sino, botão do herói e etapas; ícones para Orçamento, Pagar, Histórico, Descontos, Limites, Preço, Andamento.
- Fotos da web por padrão (busca por palavras em inglês, com `busca_auto`); a ilustração fica por baixo se a foto não carregar. `--sem-fotos-online` desliga.
- Formulário sem campos vira só os botões (antes sobrava um cartão vazio).

## 2026-12-04.1 (revisão do primeiro teste da Rota Certa e feedback do Eduardo)
- **A skill guia os próximos passos e pergunta o que o usuário quer fazer agora:** `proximos_passos.py` e bloco `PRÓXIMOS PASSOS` na saída do `gerar_md.py` (até 4 opções conforme perguntas em aberto, protótipo, cortes e status; rejeição tem as suas); passo 8 do procedimento e item 10 da resposta no chat, com a pergunta como última linha.
- Número do chat copiado do script (chat e markdown não divergem); pergunta ao cliente só do que a transcrição não respondeu; "a confirmar" e "fora da conta" viram pergunta ou ponto em aberto com dono; resposta do gerente vale pela leitura literal; chat na mesma linguagem simples do markdown.
- "1 jornadas a confirmar" corrigido para o singular.
- "Coordenação de Dados" (herdada da origem, não existe na Fluxo) trocada por "coordenação responsável por dados (a definir quem)".

## 2026-12-03.4 (regras de UX/UI)
- `design-system/SKILL.md` renomeado para `design-system/DESIGN-SYSTEM.md` (o upload exige um único SKILL.md por zip; a sub skill é lida pelo SKILL.md principal).
- Botão de voltar em toda tela que não é raiz do menu (painel ganhou "Voltar"; o app já tinha).
- Todo botão, atalho, item com seta e botão de herói sem destino, sheet ou mensagem leva à tela **"Em construção"** (criada automaticamente por plataforma, só para os perfis daquela plataforma).
- Filtro por categoria: `abas` agora filtra grade, kanban, lista e tabela (campo `categoria`) e alterna blocos inteiros (`aba: [...]`), para trocar indicadores e gráfico por loja.
- Seções responsivas (indicadores, grade, kanban, tabela, formulário, barra superior) em tablet e celular, sem rolagem horizontal da página.
- `auditar_conteudo.py` avisa quando falta filtro em tabela, lista ou grade com mais de uma loja ou categoria.

## 2026-12-03.3 (feedback do design system: imagens, "cara de IA" e explicação do protótipo)
- **Imagens:** `ds_imagem.py`. Sem imagens do cliente, a skill adiciona imagens fictícias de acordo com o contexto (`imagem.tema` + `busca`): foto do cliente (`src`) → foto fictícia online (`--fotos-online`) → ilustração por contexto nas cores da marca (offline). Blocos `imagem` e `galeria`, `imagem` em grade, lista e herói.
- **Anti-slop:** regras de conteúdo e visual em `design-system/DESIGN-SYSTEM.md`; `auditar_conteudo.py` (emoji, enchimento, nomes genéricos, clichês, exclamação, preço redondo, lista sem variedade, idioma, moeda); gerador avisa em `ANTI-SLOP`. CSS: herói chapado (sem brilho e gradiente), sem vidro nas barras, sem sombra colorida, sem grade decorativa no login, cartões com borda fina.
- **Camada "Como funciona" em todo protótipo** (`ds_guia.py`): botão no topo, marcadores numerados, balão por elemento (ao clicar, origem do dado, regras, permissão, não pode), gaveta horizontal com a explicação geral da tela; translúcida. Campos `explicacao` (tela), `nota` (bloco, item, botão). Faltando, sai inferida e marcada "a confirmar".

## 2026-12-03.1 (feedback do primeiro teste com a transcrição fictícia)
- Grafia "de CCE", "em CCE", "por CCE" em todos os textos e saídas.
- Sprint de 1 semana (`SEMANAS_POR_SPRINT`, antes fixo em 2); a planilha ainda usa 10 dias úteis (**[aberto]**).
- Linguagem acessível para o comercial: regra e tabela de troca de jargão em `saida-proposta-md.md`; termo técnico só na mensagem ao revisor e no Anexo.
- Ponto em aberto que muda escopo, prazo ou preço vira pergunta ao cliente (`muda_escopo` + `pergunta`); seção renomeada para "Perguntas para o cliente (via gerente)".
- Numeração automática das seções (some o buraco entre 11 e 13); fluxo principal sem `dados` sai "a confirmar" com aviso.
- Conferência do preço com o padrão de CCE (R$ por dia útil e faixa de contratos) dentro da seção de precificação.
- **Sub skill `design-system/`** (2026-12-03.2): marca entra por variáveis (escala `--b50..900`, neutros com a matiz da marca, raio, fonte, tema claro e escuro); painel web (menu lateral, busca, indicadores com minigráfico, gráfico, tabela com busca e filtros, kanban) e app mobile (barra de status, título grande, hero, atalhos, abas flutuantes, botão fixo, sheet, tela de sucesso, timeline); `auditar_ds.py`; kitchen sink de exemplo.
- Protótipo v2 (substituído pela sub skill): design system de app (painel web com menu lateral, indicadores, status coloridos, kanban; app mobile com barra, abas, listas, etapas e botão fixo; seletor Web/Mobile).

## 2026-12-02.2
- Documento de rejeição no F0 (`[Rejeição CCE] {projeto}.md`), com critério, citação, caminhos, mensagem ao revisor e rascunho ao cliente.
- Protótipo navegável de alta fidelidade, como o sistema (login por perfil, menu, telas clicáveis com todas as features; sem modo guiado nem mapa); a precificação mostra a equipe só por cargo e quantidade, sem nomes.
- `extrair_branding.py` (site salvo, CSS, PDF ou URL) e passo de pedir a referência de branding.
- `extrair_branding.py` lê os códigos hex escritos no PDF (manual de marca) antes das cores renderizadas; `teste-manual/` com transcrição e manual de marca fictícios.
- Leitura de transcrição em dois formatos (com horário; resumo mais transcrição completa sem horário), sem depender de uma ferramenta específica de notas.
- Campo `lacunas_transcricao` no JSON; linguagem e exemplos reescritos para a CCE.

## 2026-12-02.1
- Primeira versão da skill de CCE: F0 com os critérios da reunião de 01/12, saída em markdown, precificação provisória, protótipo v0, testes de regressão e de bordas.
