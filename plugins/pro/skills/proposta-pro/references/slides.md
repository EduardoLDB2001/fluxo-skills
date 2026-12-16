# Slides da proposta PRO

Ordem fixa. Teto de 13 slides (playbook). Novos na v0.8: **Voz do cliente** (3 a 5 falas literais, com fonte) e **Custo da dor** (a conta da calculadora de ROI aceita pelo cliente; opções com ganho e payback), antes do Problem Statement. Cada slide leva notas do apresentador (padrão do playbook, reunião 3). O slide não muda; mudam o conteúdo e a ênfase por variação (`variacoes.md`). Títulos são frases com conclusão, nunca rótulos. Cada título vem do campo `titulo` da seção no md.

## 1. Capa (obrigatória, fora da contagem)
- Objetivo: identificar proposta, cliente e data.
- Obrigatório: cliente, projeto, data, equipe (sem inventar nomes; "a confirmar" se não houver).
- Os campos vêm da Meta do md; se faltar algum, a skill pergunta ao consultor.
- Acima do título vai o nome do documento (Meta `documento`: "Proposta comercial", "Contraproposta"), nunca o nome da empresa. A data aparece só como mês e ano. A linha branca fica logo abaixo do título, sem espaço. Abaixo da linha, o subtítulo (Meta `subtitulo`): cliente, detalhe do escopo e foco, em uma ou duas linhas. Opcionais: `local`, `equipe` em itálico.
- Visual: fundo escuro liso com arcos só à direita, fora do texto. Foto de fundo só aqui e só se a Meta trouxer `foto_capa: sim`. Nenhum outro slide usa foto nem arcos.

## Regras de layout (valem para todos os slides)
- Fundo branco ou preto liso; sem foto e sem arcos atrás de texto. Texto nunca ultrapassa a caixa: auto-ajuste de fonte e `qa_pptx.py` antes de entregar.
- Tabelas no estilo limpo: sem preenchimento, cabeçalho cinza em caixa alta, fios finos, número laranja na primeira coluna, última coluna tonalizada quando é a de destaque.
- Investimento: slide branco com três cards, a Construção em card escuro e mais alto, barras de progresso de 1 a 3 segmentos, valor grande em laranja. Próximos passos: moldura escura, passos datados à esquerda e painel laranja com o que precisamos do cliente. Fora o painel laranja do fechamento, sem faixa laranja gigante.
- Referência visual: proposta real de 18 slides, só para o visual; a skill entrega corpo menor e sempre três opções de preço.

## 2. Resumo executivo (obrigatório)
- Objetivo: ler sozinho e soar como o resumo de um acordo.
- Obrigatório: os três pilares (Exploração, Construção, Resolução) em uma frase cada, a dor e o resultado esperado.
- Opcional: uma fala literal do cliente.
- Variação: muda o que fica em destaque (custo da dor, gargalo, controle, decisão).
- Origem: ficha e md de estrutura.
- Visual: três colunas numeradas separadas por linha fina; faixa inferior com dor e resultado.

## 3. Problem Statement (obrigatório, destacado)
- Objetivo: o cliente se sentir entendido.
- Obrigatório: a frase principal do statement (destaque grande, sozinha), o impacto da dor (custo em reais com a conta aberta, ou risco com o que acontece se nada mudar), quem sofre, o que acontece, como saberemos que resolveu. Fala literal do cliente com fonte, quando houver.
- Opcional: dado de contexto (volume, frequência).
- Variação: define qual campo abre o apoio (custo, gargalo, escala, decisão).
- Bloqueante: sem Problem Statement (a frase principal) ou sem impacto da dor, a proposta não é gerada.
- Origem: ficha e transcrição. Rotas: C, B, D.
- Visual: moldura escura (título, linhas e rodapé claros, logo branco); statement grande com régua laranja; campos em apoio menor, com o impacto em destaque.

## 4. Por que agora (opcional)
- Entra só com gancho datado, mudança de mercado ou impacto que cresce com o tempo.
- Conteúdo: o gancho e a consequência de esperar.
- Origem: ficha ou consultor. Sem gancho, omitir.
- Visual: faixa laranja de impacto atravessando o slide, com o gancho em branco; a consequência abaixo.

## 5. Abordagem em três fases (obrigatório)
- Objetivo: mostrar o caminho do problema à solução.
- Obrigatório: Exploração, Construção e Resolução em sequência numerada, com o que o cliente recebe em cada uma; abaixo, a gestão da mudança em cinco passos.
- Gestão da mudança (lógica ADKAR): entender por que mudar, querer mudar, saber como, conseguir fazer, manter. Cada passo traz **quando acontece** e **o que fazemos neste cliente**, em uma linha. Encaixe padrão dos passos nas fases:

| Passo | Quando, por padrão | O que costuma ser |
|---|---|---|
| Entender por que mudar | Exploração | Mapa de Decisão com a dor em R$ mostrada a quem opera, não só ao decisor |
| Querer mudar | Construção | Problem Statement e to-be desenhados com o time que vai usar |
| Saber como | Construção (fim) ou Resolução, mês 1 | POP, treinamento prático e artefato testado com casos reais |
| Conseguir fazer | Resolução | Uso assistido, ritual de indicador, tratamento de resistência |
| Manter | Resolução (fim) e Retorno de 60 dias | Multiplicador interno, dono do indicador, medição com o mesmo método |

  Se o cliente comprar só a Exploração, os passos 3 a 5 ficam com o cliente: dizer isso na nota do apresentador, sem esconder.
- Opcional: a trilha escolhida.
- Variação: muda a ênfase entre as fases.
- Visual: chevrons em degradê para as fases; faixa de cinco setas em escala pêssego → laranja para a gestão da mudança.

## 6. Ferramentas da trilha (opcional)
- Entra só se a trilha pedir um artefato específico.
- No máximo três, uma linha cada, dizendo o que fazem pelo cliente. Não é lista de métodos.
- Origem: md, pela trilha.

## 7. Cronograma (obrigatório)
- Gantt por fase com semanas, reuniões previstas e marcos; a gestão da mudança aparece como marco na Resolução.
- Origem: dimensionamento (cenário provável) ou consultor. Prazo nunca é calculado aqui.

## 8. Entregáveis por etapa (obrigatório)
- Tabela: fase, entregável, critério de aceite. O artefato de uso (e a marcha) aparece aqui, marcado.
- Variação: muda quais entregáveis ganham destaque.
- **Critério de aceite é indicador com meta calculável**: número, percentual ou prazo que dá para conferir sem opinião. Bom: "checklist usado em pelo menos 80% dos pedidos novos na semana 2"; "modelo com 30 peças históricas cadastradas"; "tempo de resposta medido em 20 orçamentos com o mesmo método da linha de base". Ruim: "aprovado pelos sócios", "validado com o time" (aprovação é marco, não critério). O validador recusa critério sem número.
- Origem: md (vem pronto do `dimensionamento-pro`). Sem critério de aceite, PENDENTE e pergunta.

## 9. Retorno de 60 dias (obrigatório)
- Indicador, como medir, quem mede, meta ou direção. Opcional: valor de partida, se o cliente souber.
- Variação: tipo de indicador (custo, tempo, volume, decisão).
- Origem: ficha e consultor. Rota se faltar: B; D com o cliente.
- Visual: linha do tempo (linha de base na imersão, entrega e implementação, 60 dias depois); os 60 dias contam a partir da entrega, e o título e o rótulo devem dizer isso sobre um painel escuro com o indicador e a meta.

## 10. Case (opcional)
- Cliente ou segmento, problema, o que foi feito, o que mudou; qualitativo se não houver número. Sem exigência de resultado medido.
- Vem antes do investimento, para a prova aparecer antes do preço.
- Fonte dos cases: a confirmar (pasta ou arquivo ainda não definido). Até lá, pergunte o caminho ao consultor; sem case, omitir o slide.

## 11. Investimento em três opções (obrigatório)
- Fluxos que o cliente citou mas que ficaram fora da prioridade entram como **opcionais**, no rodapé do slide, com prazo e valor a mais (itens `OPCIONAL | nome | + semanas | + valor`). Nunca somem da proposta.
- As opções têm os nomes das fases e são cumulativas: **Exploração** (só a Exploração), **Construção** (Exploração + Construção) e **Resolução** (as três fases). A Construção é a recomendada por padrão: é a menor opção que deixa o artefato de uso rodando.
- Cada card: nome da fase, linha "o que inclui", até 4 itens de escopo, valor, prazo e parcelas por marco (percentuais somando 100). A Resolução pode trazer mensalidade (coluna `mensalidade`).
- Origem: só dimensionamento ou valores informados pelo consultor. Nunca calcula. O slide mostra o valor sem nenhuma marcação de origem; "informado pelo consultor" nunca aparece.
- Único slide com condições comerciais.
- Visual: cards claros (`#F3F0EB`) para Exploração e Resolução; card escuro, mais alto, com rótulo "Recomendada" para a Construção. Barras no topo: 1, 2 ou 3 segmentos laranja, mostrando quantas fases a opção inclui.

## 12. Fora do escopo e premissas (obrigatório)
- Lista curta do que não está incluído e do que o cliente precisa dar (acesso, pessoas, dados) para o prazo valer. Opcional: riscos conhecidos.

## 13. Próximos passos (obrigatório)
- Pede a decisão: qual opção e qual data de início, com o contato de quem fecha. Opcional: validade da proposta (só se informada).
- Nunca termina em "Obrigado".
- Retoma o Problem Statement em uma frase antes dos passos.
- Visual: moldura escura; à esquerda, até 4 passos datados (quando, passo, detalhe) separados por fio; à direita, painel laranja "Para começar, precisamos de", com até 4 itens (a escolha da opção e a data de início sempre primeiro) e o contato no rodapé do painel.
- A proposta não termina numa frase de efeito: termina na decisão.

## Regra de card
Texto que não tem barra, faixa ou painel próprio vai dentro de card: retângulo de cantos arredondados, fundo claro e borda fina. Destaque (recomendada, o que mudou, premissas) usa borda laranja. Um card laranja por slide, no máximo.
