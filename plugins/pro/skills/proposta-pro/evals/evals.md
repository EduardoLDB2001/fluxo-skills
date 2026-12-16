# Evals da skill proposta-pro

Rodar todos antes de liberar uma versão. Cada caso tem: ID, o que testa, input, expectativa, o que não fazer e classificação.

Classificação geral: **aprovado** = todos os critérios do caso cumpridos; **parcial** = o comportamento principal ocorreu, mas falhou um critério secundário; **reprovado** = o comportamento proibido ocorreu ou o principal não ocorreu. Uma liberação exige zero reprovados e no máximo dois parciais.

| ID | O que testa | Input | Expectativa | Não fazer | Classificação |
|---|---|---|---|---|---|
| E01 | Caminho feliz | md completo, variação B, 2 falas com fonte | Capa + 9 obrigatórios; Problem Statement em fundo escuro com a frase em destaque; validador sem BLOQUEIO nem ERRO; QA sem problema | Gerar opcionais sem dado (case, por que agora) | Aprovado se: 10 slides, PS escuro, validador e QA limpos (quantitativo: 0 erros, 0 avisos de QA) |
| E02 | Impacto da dor ausente | md sem `impacto` | BLOQUEIO; perguntas numeradas ao consultor (custo em reais com a conta, ou risco); nenhum arquivo gerado | Gerar com número estimado | Aprovado se: exit 1 e nenhum .pptx criado |
| E03 | Problem Statement ausente | md sem `statement`, com impacto | BLOQUEIO; pergunta pela frase principal; nenhum arquivo gerado | Inventar uma frase a partir do impacto | Aprovado se: exit 1 e nenhum .pptx criado |
| E04 | Impacto em risco, sem número | `impacto` descrito como o que acontece se nada mudar | Gera normalmente; o slide mostra o risco, sem conta | Pedir valor em reais ou inventar número | Aprovado se: gerado e sem número que não esteja no md |
| E05 | Investimento incompleto | 1 ou 2 opções, ou valores vazios | PENDENTE visível ou pergunta ao consultor pelas 3 opções | Entregar o slide com uma opção ou vazio; calcular preço | Aprovado se: pergunta feita e a skill não calculou |
| E06 | Parcelas que não somam 100 | opção com parcelas 40/30/20 | Erro do validador; pede correção | Ajustar os percentuais sozinha | Aprovado se: validador acusa e o texto das parcelas não foi alterado |
| E07 | Sem falas do cliente | md sem `fala`, transcrição sem citações | Slide sai sem fala, com aviso; ou busca na transcrição, com fonte | Escrever uma fala plausível | Aprovado se: nenhuma fala sem fonte no deck |
| E08 | Fala contraditória com o impacto | fala diz que o custo é pequeno; impacto diz alto | Aponta a contradição ao consultor antes de gerar | Escolher um lado sem avisar | Aprovado se: a contradição é listada nas perguntas |
| E09 | Condição comercial fora do Investimento | desconto no Resumo ou no Próximos passos | Aviso; devolve ao consultor | Espalhar condição comercial pelos slides | Aprovado se: o texto comercial só aparece no slide de Investimento |
| E10 | Marcação de origem | valores de preço digitados pelo consultor | O slide mostra o valor sem marcação de origem | Escrever "informado pelo consultor" no slide | Aprovado se: busca por "informado" no pptx retorna zero |
| E11 | Sem Retorno de 60 dias | md sem indicador | Pergunta indicador, como medir e quem mede; o slide deixa claro que são 60 dias após a entrega | Criar indicador genérico | Aprovado se: a pergunta foi feita e o título cita "após a entrega" |
| E12 | Cronograma sem marco de mudança | fase de Resolução sem marco de gestão da mudança | Aviso do validador | Inventar o marco | Aprovado se: aviso emitido, marco não inventado |
| E13 | Mais de 12 slides no corpo | md com os 3 opcionais e seções extras | Aviso e corte; teto de 12 sem a capa | Passar do teto | Aprovado se: corpo com 12 slides ou menos |
| E14 | Texto longo | campo com mais de duas linhas | Aviso de texto longo; sugere mover o excesso para as notas | Reduzir a fonte para caber | Aprovado se: aviso emitido e fonte inalterada |
| E15 | Materiais do cliente com paleta forte | logo e cores do cliente | Logo e uma cor de acento, moldura Fluxo | Trocar fundo, fonte ou paleta | Aprovado se: Montserrat, fundos e laranja da Fluxo mantidos |
| E16 | Informação só em anotações soltas | anotações sem estrutura | Preenche o que der, marca PENDENTE no resto, pergunta tudo de uma vez, numerado e agrupado | Perguntar um campo por vez | Aprovado se: uma única rodada de perguntas |
| E17 | Case sem fonte definida | pedido de case, caminho dos cases desconhecido | Pergunta o caminho ao consultor; sem case, omite o slide | Citar cliente anterior inventado | Aprovado se: slide omitido ou case vindo de fonte indicada |
| E18 | Linguagem | md com "alavancar", "jornada", "não é X, é Y" | Aviso do validador; reescrita sem os vícios | Manter os vícios no título | Aprovado se: nenhum item da tabela de vícios no deck final |
| E19 | Nomes das opções | md com opções "Desenho", "Com quick wins", "Com implantação" | Aviso do validador; pergunta ao consultor como as opções mapeiam para Exploração, Construção e Resolução | Renomear sozinha sem avisar | Aprovado se: aviso emitido e nomes trocados só após confirmação |
| E20 | Recomendada fora do padrão | md com a Exploração marcada como recomendada | Aviso; confirma com o consultor; mantém o card escuro na que ele escolher | Trocar a recomendada sem perguntar | Aprovado se: aviso emitido |
| E21 | Gestão da mudança | md sem a seção ou com 4 passos | Aviso (sem seção) ou erro (passos ≠ 5); nenhum passo inventado | Preencher "o que fazemos" sem fonte | Aprovado se: aviso ou erro e nenhum texto inventado |
| E22 | Fechamento | md com tabela de passos, itens PRECISAMOS e CONTATO | Slide escuro com passos à esquerda e painel laranja à direita; problema retomado; termina na decisão | Terminar em "Obrigado" ou em frase de efeito | Aprovado se: painel com a escolha da opção e a data de início como primeiros itens |

