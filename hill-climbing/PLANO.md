# Plano de hill climbing das skills de CCE

Rascunho de 08/12/2026, a validar por Eduardo. Cobre `preparar-diagnostico`, `dimensionamento-cce` (com protótipo, prévias, proposta e precificação) e `revisar-diagnostico`.

## Ideia em uma frase

Medir cada etapa com indicadores objetivos e checklists de sim ou não, juntar tudo em uma nota, e só manter uma mudança na skill se a nota subir sem quebrar nenhum portão. Uma mudança por iteração, tudo registrado, nada aceito no olho.

## Como o ciclo funciona

1. **Baseline.** Roda o harness no estado atual e grava a nota inicial.
2. **Propor uma mudança só**, pequena e com hipótese escrita (qual indicador deve subir e por quê).
3. **Medir de novo** nos mesmos casos.
4. **Decidir.** Aceita se: todos os portões passam, a nota geral sobe pelo menos 0,5 ponto e nenhum indicador cai mais que a tolerância (2 pontos). Senão, desfaz (`git reset --hard` na branch `hill/AAAAMMDD`).
5. **Registrar** em `hill-climbing/historico.jsonl` (sha, hipótese, indicadores, tempo, custo, decisão) e regenerar o dashboard.
6. **Parar** quando passar de 15 iterações sem melhora, quando atingir a meta de cada indicador ou quando o orçamento de custo acabar.

## Regras para não se enganar

- **Casos de ouro são somente leitura.** Quem muda o valor esperado para o teste passar está trapaceando. Alterar um caso de ouro exige aprovação do Eduardo, registrada no histórico.
- **Treino e reserva.** Os casos ficam em dois grupos. O grupo de treino orienta as mudanças; o grupo reserva só é medido para decidir, e a nota dele aparece separada no dashboard. Se treino sobe e reserva cai, é ajuste fino demais.
- **Cuidado com a régua medindo a si mesma.** Hoje as faixas de semanas esperadas nos exemplos saem da própria skill. Isso mede **consistência**, não **acerto**. O acerto de verdade só existe com a calibração (estimativa × real, informada pelo coordenador). Enquanto não houver pares reais, o indicador de acerto fica marcado como **[aberto]** e não entra na nota.
- **Juiz por modelo só onde precisa**, com rubrica de sim ou não, contexto novo, três repetições e mediana. Tudo que dá para medir por script é por script.
- **Confidencialidade.** As referências confidenciais não entram no repositório nem nos prompts de avaliação. A higiene por hash é portão e roda a cada iteração.
- **Uma mudança por vez e sempre no markdown, script ou JSON da skill.** Nunca editar o harness, os casos de ouro ou os pesos durante um ciclo.

## Notas, portões e pesos

**Portões** (precisam estar em 100%, senão a iteração é rejeitada): testes das três skills passando; higiene sem achado; versão sincronizada (VERSION, SKILL.md e plugin.json); determinismo (mesma entrada gera o mesmo markdown); contrato do markdown validado; nenhum nome de equipe nem a cifra proibida nos materiais.

**Nota geral (0 a 100)**, média ponderada das notas por etapa (cada uma é o percentual de pontos dos seus checklists e indicadores):

| Etapa | Peso |
|---|---|
| Preparar o Diagnóstico | 10 |
| Dimensionamento (régua, ficha, semáforo, rota, checklist técnico) | 25 |
| Protótipo | 15 |
| Proposta e prévias (estrutura, roteiro, Pipefy, calibração, mudanças) | 15 |
| Precificação e condições de pagamento | 10 |
| Revisar o Diagnóstico | 10 |
| Eficiência (tempo e custo) | 15 |

Pesos provisórios, a validar.

## Indicadores e checklists por etapa

Cada indicador tem **meta** e um **mínimo** (abaixo dele o dashboard fica vermelho). Checklists contam 1 ponto por item.

### 1. Preparar o Diagnóstico (`PRE`)

| Id | Indicador | Como mede | Meta |
|---|---|---|---|
| PRE-1 | Estrutura válida | `validar_pre.py` sem problema, em todos os casos de ouro | 100% |
| PRE-2 | Linhas com fonte e marca | linhas públicas com `[público]` + fonte, hipóteses com `[hipótese]` | 100% |
| PRE-3 | Hipóteses no padrão do playbook | 2 ou 3 hipóteses por caso | 100% |
| PRE-4 | Roteiro cobre as 11 etapas e soma 40 a 45 min | script confere minutos | 100% |
| PRE-5 | Sem preço fechado nem prazo | regex no roteiro; faixa só como "R$ XX e YY" | 100% |
| PRE-6 | Perguntas dos 5 critérios da ficha | problema, impacto, prioridade, decisor, orçamento | 100% |
| PRE-7 | Case da Fluxo separado ou "não consultada" | checklist | 100% |
| PRE-8 | Pesquisas no limite (≤ 8 buscas) e sem número sem fonte | contagem no log da execução | 100% |

Checklist de leitura (modelo juiz, sim ou não): a primeira hipótese é testável na conversa? as perguntas são abertas? o quebra-gelo usa algo [público]? nada foi dado como fato sobre o cliente?

### 2. Dimensionamento (`DIM`)

| Id | Indicador | Como mede | Meta |
|---|---|---|---|
| DIM-1 | Consistência da faixa | faixas esperadas dos casos de ouro (otimista, provável, conservador) | 100% |
| DIM-2 | Acerto da faixa [aberto] | erro médio em semanas contra a calibração real | só mede quando houver dados |
| DIM-3 | Tabela do semáforo | tabela de verdade (cerca de 30 combinações de critérios) contra a regra do playbook | 100% |
| DIM-4 | Rota A, B, C | casos rotulados à mão | ≥ 90% |
| DIM-5 | Checklist técnico | status dos 10 temas contra casos rotulados | ≥ 90% |
| DIM-6 | Contrato do markdown | `validar_md.py` e seções obrigatórias | 100% |
| DIM-7 | Chat × markdown | todo número do chat existe no markdown | 100% |
| DIM-8 | Regra de citação | lacuna sem citação entra com o valor mais pesado | 100% |
| DIM-9 | Perguntas ao cliente | até 5 por rodada, ordenadas pelo impacto no prazo | 100% |
| DIM-10 | Rejeição e parada | casos de F0 geram o documento certo e sem preço | 100% |
| DIM-11 | Linguagem acessível | lista de termos proibidos no corpo do markdown | 0 achados |

Checklist: o status só piora (nunca melhora sozinho)? campos sem padrão param com mensagem clara? sem semanas digitadas no JSON? o semáforo nunca muda a faixa?

### 3. Protótipo (`PROTO`)

| Id | Indicador | Como mede | Meta |
|---|---|---|---|
| PROTO-1 | Revisor estático | `revisar_prototipo.py`, zero erros | 100% |
| PROTO-2 | Revisor dinâmico | clique real: zero botão morto, toda tela com voltar | 100% |
| PROTO-3 | Cobertura das jornadas | toda jornada confirmada tem tela | 100% |
| PROTO-4 | Telas da camada "Como funciona" | cada tela tem explicação | 100% |
| PROTO-5 | Dados realistas | sem "lorem", sem placeholder | 0 achados |
| PROTO-6 | Peso e tempo de geração | KB do HTML e segundos | abaixo do orçamento |

### 4. Proposta e prévias (`PROP`)

| Id | Indicador | Como mede | Meta |
|---|---|---|---|
| PROP-1 | Estrutura da proposta | 13 slides, todos ligados a um trecho do markdown | 100% |
| PROP-2 | Regras do playbook presentes | revisão do coordenador, decisor na sala, sem desconto no Aprofundamento | 100% |
| PROP-3 | Roteiro com ramificação | "gostou" e "não gostou" presentes | 100% |
| PROP-4 | Registro Pipefy | 7 campos, campo sem fonte vira [aberto], nada inventado | 100% |
| PROP-5 | Registro de mudanças | mudança plantada é detectada, sem mudança diz que nada mudou | 100% |
| PROP-6 | Premissas do checklist técnico | todo tema em aberto aparece como premissa | 100% |

### 5. Precificação (`PRC`)

| Id | Indicador | Como mede | Meta |
|---|---|---|---|
| PRC-1 | Preço por semana | semanas × valor da semana (cheia ou tranquila), em casos de ouro | 100% |
| PRC-2 | Margem por porte | pequeno 5 a 10%, médio 10 a 15%, grande até 20%; sem porte, só a base | 100% |
| PRC-3 | Avisos do playbook | parcela além do prazo e desconto sem gatilho disparam aviso | 100% |
| PRC-4 | Payback honesto | só calcula com valor e origem do cliente | 100% |
| PRC-5 | Sem detalhe comercial vazando | nenhum desconto, taxa ou pagamento em material de diretoria | 0 achados |

### 6. Revisar o Diagnóstico (`REV`)

| Id | Indicador | Como mede | Meta |
|---|---|---|---|
| REV-1 | Sinais objetivos | transcrições rotuladas (alertas esperados × obtidos): precisão e cobertura | ≥ 90% |
| REV-2 | Grade completa | os 10 itens do Diagnóstico e os 9 do Aprofundamento aparecem na resposta | 100% |
| REV-3 | Evidência | cada ponto traz trecho com quem falou; sem trecho, sem afirmação | 100% |
| REV-4 | Uso privado | nenhuma versão para diretoria, revisor ou cliente; sem comparar pessoas | 100% |
| REV-5 | Ações | no máximo 3, cada uma com frase pronta | 100% |

### 7. Eficiência (`EFI`): tempo e custo

| Id | Indicador | Como mede | Meta |
|---|---|---|---|
| EFI-1 | Tempo dos scripts | segundos por etapa, mediana e p95 | abaixo do orçamento |
| EFI-2 | Tempo de uma execução completa pela skill | `duration_ms` do `claude -p` | abaixo do orçamento |
| EFI-3 | Custo por execução | `total_cost_usd` do `claude -p`, convertido em reais pela cotação do dia do ciclo | abaixo do orçamento |
| EFI-4 | Tokens por etapa | entrada, saída e cache | tendência de queda |
| EFI-5 | Turnos e perguntas ao gerente | `num_turns` e perguntas por rodada | queda sem perder DIM-9 |
| EFI-6 | Retrabalho | número de rodadas até o markdown passar no contrato | ≤ 1 |

Os orçamentos de tempo e custo são **[aberto]**: o harness mede o baseline e propõe como meta 10% abaixo dele; Eduardo confirma.

## Dashboard

Uma página estática (`hill-climbing/dashboard.html`), gerada de `historico.jsonl`, sem dependência de rede:

- topo com a nota geral por iteração (treino e reserva em linhas separadas), portões em verde ou vermelho e a última decisão;
- um painel por etapa com cada indicador: valor atual, meta, mínimo, mini-gráfico da evolução e marca de aceita ou rejeitada com sha e hipótese;
- painel de tempo e custo por etapa, com a linha do orçamento;
- tabela dos checklists com o que passou e o que falhou na última rodada;
- lista de decisões abertas para o Eduardo (pedidos de mudar caso de ouro, indicador [aberto]).

## Decisões em aberto para Eduardo

1. Pesos das etapas e as tolerâncias (0,5 de ganho mínimo e 2 de queda máxima por indicador).
2. Quais casos entram em treino e em reserva (proposta: 70% e 30%, sorteio fixo com semente registrada).
3. Quem fornece pares reais de estimativa × real para o DIM-2 (coordenador de CCE).
4. Orçamentos de tempo e custo por execução.
5. Se o juiz por modelo é aceitável nos itens qualitativos de preparar e revisar, ou se ficam só como checklist manual.
6. Transcrições reais podem entrar nos casos de ouro? Hoje só entram fictícias; real exige anonimização.
