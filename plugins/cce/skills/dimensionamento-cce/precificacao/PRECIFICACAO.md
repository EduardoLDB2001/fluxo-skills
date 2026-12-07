# Sub-skill: precificação e condições de pagamento (prévia)

Vive dentro de `dimensionamento-cce` porque usa o mesmo preço e o mesmo score. **Prévia v0, a validar.** Serve para o gerente comercial e o revisor de CCE verem, antes da reunião de proposta, o que cada condição de pagamento significa na prática.

## O que faz

1. Pega o preço provisório (fases × custo semanal × markup; `scripts/precificacao.json`), com a margem de preço do score se o usuário pedir (`--margem 0.2`).
2. Simula as condições de `precificacao/condicoes.json`: entrada, parcelas, desconto e taxa. Mostra o que a Fluxo recebe líquido e o custo de cada condição.
3. Calcula o payback **só** se a ficha tiver o impacto mensal em reais dito pelo cliente, com origem. Sem isso, não calcula e devolve a pergunta que falta.

`python3 -I precificacao/condicoes_pagamento.py <proposta.json> [--condicoes arquivo.json] [--margem 0.2]`

## Regras

- **Os valores de `condicoes.json` são exemplos, não política.** Desconto, entrada, parcelas e taxa de cartão são **[aberto]** (Augusto e Frank definem). O script não tem número próprio: trocou o JSON, mudou a conta.
- Nada disso vai para material da diretoria da Fluxo: detalhes comerciais ficam só com o gerente comercial e o revisor de CCE.
- Payback é o impacto que o **cliente** estimou; nunca apresentar como promessa de retorno.
- Esta etapa não muda a faixa de semanas nem o status do dimensionamento.

## Em aberto

- **[aberto]** Quem é o dono da política de preço e de condições (hoje a planilha do Pimentel é a fonte do custo; condições não têm fonte).
- **[aberto]** Se a Fluxo quer ver payback na proposta ou só como apoio interno.
