---
name: dimensionamento-cce
description: Dimensiona projetos de software de CCE (Fluxo) — sites, webapps, PWAs, apps e painéis — a partir da transcrição da reunião de diagnóstico, de documentos do cliente ou de uma explicação no chat. Devolve um markdown com faixa de semanas (otimista, provável, conservador), jornadas confirmadas, preço provisório, perguntas para o gerente e mensagem para o revisor de CCE, que alimenta a skill de proposta e o protótipo. Use quando pedirem para dimensionar, estimar prazo ou preço, "cabe em X semanas?", "isso é viável?", ou quando colarem a transcrição de uma reunião de diagnóstico ou de aprofundamento com cliente de CCE.
---

# Skill de Dimensionamento — CCE (Fluxo)

**Versão desta skill: `2026-12-08.1`** (v0; alterações em `CHANGELOG.md`).

Transforma a **reunião de diagnóstico** (e, se houver, a de aprofundamento) numa **faixa de semanas** defensável, com as jornadas que o cliente confirmou, o que falta perguntar e o que o revisor de CCE precisa avaliar. O usuário é o **gerente** (comercial), que talvez não tenha formação técnica. O revisor de CCE sempre revisa antes de virar proposta.

> **Estado da régua (leia antes de confiar nos números).** Os pesos em semanas e a estrutura de fatores são **pesos de partida, não calibrados para a CCE**. A reunião de 01/12/2026 decidiu que o dimensionamento reflete a capacidade de execução que a Artefato estima, a ser revisada pelo Frank e depois com a equipe (pedido de "mais gordura"), sem calibrar em projetos antigos. Toda saída diz isso. **[aberto]** pesos, composição de equipe e preço; stack padrão; design.

**Onde fica no processo:** Diagnóstico → **esta skill** → markdown (contrato v1, `contrato-md.md`) → protótipo → Aprofundamento → atualização → proposta (skill de proposta) → reunião de proposta. Antes do Diagnóstico existe a skill `preparar-diagnostico`; depois dele, `revisar-diagnostico` (só para o usuário). A unidade é **semana/sprint**, não ponto. O alerta de funcionalidade acima de 13 pontos, que o Pimentel usa hoje, não existe aqui; o equivalente é jornada atípica ou de regra específica (F3).

## Arquivos (ler sob demanda)

| Arquivo | Quando ler |
|---|---|
| `fatores/F0-viabilidade.md` | **Sempre, antes de tudo.** Rejeita (🚫) ou para (🚩) |
| `fatores/README.md`, `fatores/glossario.md` | **Sempre.** Índice, decisões em aberto, definição única dos termos (o glossário vence) |
| `fatores/F1` a `F6`, `F3-integracoes` | Sempre: pergunta, onde ler, o que fazer sem resposta e pesos de cada fase |
| `leitura-transcricoes.md` | **Sempre que houver transcrição**: formatos de transcrição aceitos, o que é escopo, inventário de jornadas, lacunas |
| `insumos-e-perguntas.md` | Quando **não** houver transcrição (o gerente explica no chat) e para o vocabulário negócio → técnico |
| `regua-dimensionamento.md`, `regra-fronteira-e-faixa.md` | Faixa final, quando parar, desempate entre linhas, "O que cortar" |
| `saida-proposta-md.md`, `contrato-md.md` | No fim: o contrato do JSON e do markdown de saída; `contrato-md.md` diz o que quem consome pode contar que existe |
| `previa-aprofundamento.md`, `scripts/gerar_previas.py` | Se pedirem roteiro do aprofundamento, requisitos técnicos ou a atualização depois da reunião (prévias v0) |
| `precificacao/PRECIFICACAO.md`, `precificacao/condicoes_pagamento.py` | Se pedirem condições de pagamento ou payback (sub-skill, prévia; valores são exemplos) |
| `terminologia.md` | Sempre que escrever para o usuário: termos de CCE e Fluxo (o teste de higiene barra o resto) |
| `prototipo.md` | Quando pedirem o protótipo: branding, esquema de telas e protótipo navegável |
| `scripts/calcular_faixa.py` | Sempre, para a conta (nunca somar de cabeça) |
| `scripts/gerar_md.py`, `scripts/precificacao.json` | No fim: gera o markdown, o status e o preço |
| `scripts/qualificacao.py`, `scripts/avanco.py`, `scripts/checklist.py` | Ficha de qualificação com semáforo, decisão de avanço, rota A/B/C (provisória) e checklist técnico de 10 temas |
| `scripts/validar_md.py`, `scripts/higiene.py` | Conferir o contrato do markdown; conferir confidencialidade (termos e trechos) |
| `scripts/gerar_prototipo.py`, `scripts/extrair_branding.py`, `scripts/revisar_prototipo.py` | Protótipo navegável em HTML, extração de branding e revisor que clica em tudo antes de entregar |
| `exemplos/` | Casos de referência, só em semanas e como **teste de regressão**; não são projetos de CCE |
| `TESTE.md` | Como testar a skill |

## Procedimento

1. **Ler a entrada.**
   - **Transcrição** (qualquer um dos formatos de `leitura-transcricoes.md`): seguir `leitura-transcricoes.md`. Preparar (quem é cliente, o que descartar), separar o confirmado da ideia solta e montar o **inventário de jornadas**, com foco no **MVP e no objetivo principal** do cliente. **Toda jornada da conta tem citação do cliente**; a que não tem vai para `jornadas_a_confirmar`, fora da conta.
   - **Só o diagnóstico:** o caso comum. Dimensionar, marcar ⚠️ *Estimativa preliminar, validar na segunda reunião* e dizer o **nível de inferência**: quantos itens vieram de fala do cliente e quantos são lacuna.
   - **Sem transcrição** (o gerente explica no chat, com ou sem documento): `insumos-e-perguntas.md`, sempre ⚠️ preliminar.
2. **F0** (`fatores/F0-viabilidade.md`): responder cada critério com citação. 🚫 rejeição → **parar**, não preencher F1 a F6 e **gerar o documento de rejeição** (`[Rejeição CCE] {projeto}.md`: critério, citação do cliente em `f0_citacoes`, o que mudaria a resposta, mensagem ao revisor e rascunho de texto ao cliente; para sustentação ou SLA, o caminho é vender manutenção). Sem faixa e sem preço. 🚩 parada → seguir dimensionando, mas o status fica 🚩 e **não há preço**.
3. **F1 a F6**, cada um pelo seu arquivo em `fatores/`. **Regra de citação:** a linha mais leve só entra com o trecho da reunião que a justifica (reunião, minuto, fala); sem citação, vai a mais pesada. O que as reuniões não respondem vira **lacuna**: entra na conta com o valor mais pesado, vai para `lacunas_transcricao` no JSON e volta ao gerente com a pergunta pronta (no máximo 5 por rodada, as que mais mexem no prazo primeiro). **Integrações não geram pergunta sobre documentação**: peso fixo pelo teste de `fatores/F3-integracoes.md`.
4. **Montar o JSON** (`saida-proposta-md.md`; modelo em `exemplos/ficticio-petagenda-proposta.md`). **Preencher `qualificacao`** só com o que o cliente disse (problema, indicadores, impacto, prioridade e evento crítico, decisores, orçamento, e as falas literais); o que não foi dito fica vazio e vira pergunta. Depois rodar:
   ```bash
   python scripts/calcular_faixa.py entrada.json     # só a conta, para conferir
   python scripts/gerar_md.py proposta.json --saida <pasta>
   ```
   Nenhum campo tem padrão: se faltar um, o script para e diz qual. **Nunca digitar semanas, status ou preço no JSON**: o script calcula e só deixa o status piorar. Sem Python, fazer a conta pelas tabelas de `fatores/` e dizer isso em *Observações*.
5. **Porte do cliente.** A margem do preço depende do porte (pequeno, médio ou grande). Procurar o porte na transcrição (equipe, unidades, faturamento, filiais) e registrar em `cabecalho.porte_cliente` com a origem; se não estiver claro, **perguntar ao usuário** na mesma resposta. Sem resposta, o script usa o porte médio por padrão e avisa que foi assumido.
5b. **Scorecard de qualificação, rota e checklist técnico.** O script pinta cada critério da ficha (problema, impacto, prioridade, decisão, investimento) de verde, amarelo ou vermelho ("não discutido" é amarelo; vermelho só com afirmação explícita do cliente) e aplica a regra do playbook comercial: 4 ou 5 verdes e nenhum vermelho avançam para o protótipo; vermelho em Decisão ou Investimento pede mais uma conversa curta; 2 ou mais vermelhos encerram com a porta aberta. Casos que o playbook não cobre viram "mais uma conversa" e o script avisa. Sugere a **rota A, B ou C** (provisória; a decisão final é do gerente com o coordenador, no fim do Aprofundamento) e pré-preenche o **checklist técnico** de 10 temas; tema sem resposta vira premissa escrita na proposta. **Dizer ao gerente em uma frase**, copiando a decisão do script; quem decide é o gerente. Em produto de inovação sem demanda validada, o script traz a sugestão (opcional) de um discovery de validação com PRO (a confirmar): é sugestão, nunca imposição.
6. **Fronteira** se necessário (`regra-fronteira-e-faixa.md`) e **"O que cortar"** (sempre).
7. **Protótipo e proposta juntos**, se pedido (`prototipo.md`): a proposta nasce com o protótipo (`gerar_previas.py proposta`, 13 slides do playbook ligados ao markdown), para que, se o cliente gostar no Aprofundamento, ela já esteja pronta; se não gostar, ajusta-se os dois. Antes de apresentar a proposta: revisão do coordenador, decisor na sala e rota definida. Então: antes de gerar, **pedir ao gerente a referência de branding do cliente** (link do site ou PDF). O protótipo é navegável, de alta fidelidade, com todas as features: escrever `prototipo_briefing.telas` com dados realistas (esquema em `prototipo.md`) antes de gerar.
8. **Responder no chat** no formato abaixo; o detalhe está no markdown. **Todo número do chat (status, faixa, vender, preço) é copiado da saída do script**, nunca refeito à mão: o chat e o markdown não podem divergir.
9. **Guiar os próximos passos e perguntar o que o usuário quer fazer agora** (obrigatório, em toda resposta, inclusive depois de registrar respostas do cliente, de gerar o protótipo ou de refazer a conta). O `gerar_md.py` imprime o bloco `PRÓXIMOS PASSOS` com até 4 opções para o estado atual (perguntas em aberto, protótipo já gerado, cortes, status). Mostrar as opções em uma linha cada e **terminar a resposta com uma pergunta**: usar a ferramenta de perguntas (AskUserQuestion) com as opções do script, a recomendada primeiro e marcada "(Recomendado)"; sem a ferramenta, lista numerada e "O que você quer fazer agora?". **Não executar nenhum passo antes da resposta**, salvo o que o usuário já tinha pedido na mesma mensagem (ex.: "gere o protótipo").

## Regras gerais

- **Linguagem acessível no que o comercial lê** (corpo do markdown e resposta no chat); termo técnico só na mensagem ao revisor e no Anexo (`saida-proposta-md.md`).
- **Ponto em aberto que muda escopo, prazo ou preço vira pergunta ao cliente**, em conversa simples, sem termo de contrato.
- **Nunca inventar número nem fator.** Fator que as reuniões não respondem → lacuna, com o valor mais pesado na conta e em *Suposições*.
- **Sempre marcar a origem**: `(origem: reunião de diagnóstico · 7:46 — "trecho")` (com horário) ou `(origem: reunião de diagnóstico · 18/11 · Leonardo — "trecho")` (sem horário), `(origem: reunião de aprofundamento · …)`, `(origem: documento — nome, página)`, `(origem: lacuna)`, `(origem: gerente no chat)`, `(origem: suposição da skill)`. Nunca marcar como confirmado o que veio de suposição.
- **Só os fatores contam.** Nem faixa de portfólio, nem prazo pedido pelo cliente, nem o prazo ou preço que o gerente já falou.
- **Restrição técnica → F0, não "+3 semanas".** Multitenancy com regra por tenant, integração sem API, feature sem referência e hardware viram 🚩.
- **Escopo é o que o cliente confirmou.** O que a skill acha que falta vai para *Pontos de atenção* ("as reuniões não cobrem X"), não para a conta.
- **Jornada acessória não pesa como jornada central** (fluxo simples só com as cinco respostas sim; `fatores/F3-desenvolvimento.md`). Na dúvida, fluxo comum.
- **Stack provisória: React, Nest e PostgreSQL** (decisão de Eduardo em 08/12/2026, a validar com o tech lead de CCE). Sempre como premissa a validar na imersão; não prometer fora disso.
- **Semanas off e garantia de 90 dias** ficam fora da faixa e do preço.
- **Dado do cliente fica fora de `exemplos/`.**
- **Precedente = dado, não veredito.** Comparar só em semanas, fator por fator; a skill nunca diz que um projeto vendido ou terminado estava "escopado errado".

## Parar e sinalizar

- 🚫 **Rejeitado:** stack exigida fora da padrão; SLA ou sustentação além de 90 dias. Não dimensionar; gerar o documento de rejeição.
- 🚩 **Parado:** multa por atraso, feature sem referência nem documentação, hardware (**[aberto]**), multitenancy com regra por tenant, integração sem API, prazo exigido abaixo do otimista. Dimensionar, mas sem preço e sem vender antes do revisor.
- **Infra do cliente sem acesso de CCE:** dimensionar sem deploy; a garantia não se aplica.
- **Demanda pouco detalhada:** abrir a resposta com o alerta de **assessment ou discovery antes**. O status nunca é ✅.
- **Provável acima de 26 semanas:** fora da faixa calibrada; marcar ⚠️ e sugerir quebrar em fases.
- **Dependência de dados:** chamar a coordenação responsável (**[aberto]** quem).
- **Teto de imersão: 4 semanas.** Passou, a soma é mantida e o revisor avalia.

## Resposta no chat (curta)

Público: um gerente ou assessor comercial que talvez nunca tenha programado. Sem sigla de fator (F0 a F6), sem "régua", "RN", "multitenancy"; ver a tabela de troca em `saida-proposta-md.md`. Usar "de CCE", "em CCE", "por CCE".

1. `# Projeto [nome]`
2. **Status**, uma linha: ✅ Pronto · ⚠️ Revisão do revisor de CCE (inclui preliminar e demanda pouco detalhada) · 🚩 Parado · 🚫 Rejeitado (nesse caso, o critério, a citação e o caminho do documento de rejeição).
3. **Prazo em uma frase**, com o "+" quando uma lacuna mexe na venda (frase do script).
4. **Faixa** otimista · provável · conservador; **preço provisório** (ou "não calculado: parado").
5. **Scorecard de qualificação:** verdes, amarelos e vermelhos, se recomenda mais uma conversa e a rota sugerida (linha do script). **Nível de inferência:** N jornadas confirmadas por fala do cliente, M a confirmar, K lacunas.
6. **Inventário de jornadas**, uma linha cada, com a reunião que a sustenta.
7. **Caminho do markdown** gerado.
8. **Perguntas para o cliente** (via gerente): `Assunto | O que não ficou claro | Pergunta | O que assumimos por enquanto`, ou "Sem perguntas".
9. **Os 2 ou 3 pontos de atenção mais graves** e uma linha dizendo que os pesos não foram calibrados para a CCE.
10. **Se gerou protótipo:** dizer só o que o revisor confirmou (`REVISOR: aprovado`, número de cliques, perfis e telas). Se o revisor não rodou (sem navegador), dizer que **não foi testado clicando**. Nunca "conferi e não há erros" sem isso; o que é ilustrativo (marca provisória, fotos, dados) em uma linha.
11. **Próximos passos** (bloco do script) e a pergunta "O que você quer fazer agora?" (passo 9 do procedimento). É a última coisa da resposta.

**Perguntas ao cliente: o que vale perguntar.**
- Antes de perguntar, procurar na transcrição: **não perguntar o que o cliente já respondeu**. Se a resposta foi parcial, citar o que ele disse e perguntar só o que falta (ex.: ele aceita SMS ou e-mail no começo; falta saber se WhatsApp é obrigatório).
- Todo item "a confirmar", "fora da conta" ou decidido só pela metade (ex.: "estoque fica para a segunda fase, mas quero a porta aberta") vira pergunta ou ponto em aberto com dono. Nada fica só numa tabela.
- Toda lacuna com preço ou prazo de peso (ex.: serviço de pagamento online) aparece nas perguntas ou em *Pontos em aberto*, com quem responde (cliente, Fluxo ou revisor).
- O que o gerente responde no chat vale pela **leitura literal**; a leitura mais pesada vira cenário ("se for X: venda N"), não a conta, e a resposta fica marcada "gerente no chat", não como fala do cliente.
- No chat, a mesma linguagem do markdown: sem "separação reforçada", "histórico de versões", "régua", "regra própria" nem sigla de fator; dizer o efeito ("se o cliente quiser ver e restaurar versões antigas, sobem 2 semanas").

## Protótipo: sub skill de design system
Ao escrever `prototipo_briefing.telas`, ler `design-system/DESIGN-SYSTEM.md` (variáveis de marca, blocos, ícones, regras de qualidade) e rodar `scripts/gerar_prototipo.py`. Exemplo com todos os blocos: `design-system/exemplo-kitchen-sink.json`. Regras de todo protótipo: (0) **o revisor (`revisar_prototipo.py`, automático no gerador) tem de aprovar antes de entregar; no chat, só dizer "testado clicando" se ele aprovou com cliques**; (1) sem imagens do cliente, **buscar fotos da web de acordo com o contexto** (`imagem.tema`/`busca` em inglês; reserva em ilustração); (2) **anti-slop**: rodar `design-system/auditar_conteudo.py` antes de entregar; (3) **camada "Como funciona"**: escrever `explicacao` por tela e `nota` por bloco e botão (clique, origem do dado, permissão, o que não pode); (4) **regras de UX**: voltar em toda tela interna, todo botão leva a algum lugar (senão \"Em construção\"), seções responsivas e filtro quando há mais de uma categoria (ex.: Asa Sul e Lago Norte).
