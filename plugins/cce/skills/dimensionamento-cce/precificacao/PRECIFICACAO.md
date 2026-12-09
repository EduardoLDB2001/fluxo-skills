# Sub-skill: precificação e condições de pagamento (prévia)

Vive dentro de `dimensionamento-cce` porque usa o mesmo preço e a mesma qualificação. **Prévia v0, a validar.** Serve para o gerente comercial e o revisor de CCE verem, antes da reunião de proposta, o que cada condição de pagamento significa na prática.

## O que faz

1. Pega o preço provisório por semana (semanas centrais de cada fase × R$ 2.300 na semana cheia ou R$ 1.150 na tranquila; `scripts/precificacao.json`), mais a margem do porte do cliente (pequeno 5 a 10%, médio 10 a 15%, grande até 20%; `--porte`, `--ponto min|medio|max`). Sem porte, vale o médio e o script avisa que foi assumido.
2. Simula as condições de `precificacao/condicoes.json`: entrada, parcelas, desconto e taxa. Mostra o que a Fluxo recebe líquido e o custo de cada condição.
3. Calcula o payback **só** se a ficha tiver o impacto mensal em reais dito pelo cliente, com origem. Sem isso, não calcula e devolve a pergunta que falta.

`python3 -I precificacao/condicoes_pagamento.py <proposta.json> [--condicoes arquivo.json] [--porte medio] [--ponto medio]`

## Regras

- **Regras do playbook comercial aplicadas como aviso:** parcelas dentro do prazo do projeto; desconto só com gatilho (à vista, assinatura até uma data, escopo reduzido); nenhum desconto no Aprofundamento; o preço provável é a base e o conservador é o teto.
- **Preço por semana e margem por porte:** decisão de Eduardo em 08/12/2026; a validar com Augusto. O critério para classificar o porte do cliente está **[aberto]**.
- **Os valores de `condicoes.json` são exemplos, não política.** Desconto, entrada, parcelas e taxa de cartão são **[aberto]** (Augusto e Frank definem). O script não tem número próprio: trocou o JSON, mudou a conta.
- Nada disso vai para material da diretoria da Fluxo: detalhes comerciais ficam só com o gerente comercial e o revisor de CCE.
- Payback é o impacto que o **cliente** estimou; nunca apresentar como promessa de retorno.
- Esta etapa não muda a faixa de semanas nem o status do dimensionamento.

## Em aberto

- **[aberto]** Quem é o dono da política de preço e de condições (hoje a planilha do Pimentel é a fonte do custo; condições não têm fonte).
- **[aberto]** Se a Fluxo quer ver payback na proposta ou só como apoio interno.
