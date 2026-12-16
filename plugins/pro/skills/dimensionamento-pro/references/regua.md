# Régua de dimensionamento (v1.2, dezembro de 2026)

Fonte de verdade: Régua de dimensionamento, preço e proposta, PRO · Fluxo Contínuo v1.2, e Playbook Comercial PRO v1.1. Implementada em `scripts/calcular.py`. Preço não é desta skill: está em `precificacao-pro`.

## Princípio
O prazo vem da agenda do cliente, não das horas da equipe. Unidade: o **fluxo**, um processo de ponta a ponta com início, fim e dono claros (por exemplo, "requisição até pagamento").

## Pontuação do fluxo (3.1)
Quatro fatores de 0 a 2: atividades (até 7 / 8 a 15 / 16 ou mais), sistemas (0 ou 1 / 2 / 3 ou mais), passagens entre áreas (até 1 / 2 a 3 / 4 ou mais), dado faltante (disponível / parcial / inexistente). Soma 0–2 baixa, 3–5 média, 6–8 alta. "Só levantamento" é um tipo à parte, independente da pontuação.

## Esforço do mapeamento as-is por fluxo (3.2)
Só levantamento 0,5 semana (1 reunião); baixa 0,75 (1); média 1,25 (2); alta 2 (3).

## Fórmula (4.1 e 4.2)
```
estimativa da fase = max(semanas de trabalho ÷ frentes paralelas, reuniões ÷ ritmo) + tempo de campo
prazo contratual   = estimativa × (1 + folga), arredondado para o inteiro seguinte
```
Ritmo: 2 reuniões por semana no mapeamento; 1 nas decisões; 1,5 com ponto focal dedicado. Frentes: consultores mapeando fluxos diferentes ao mesmo tempo; com um único comitê validando tudo, 1 frente. Cenários: otimista = 1,5 vez o ritmo e 0% de folga; provável = ritmo padrão e 15%; conservador = 0,75 vez o ritmo e 25%. A proposta usa o provável; o conservador é o teto interno.

## Exploração (4.3)
imersão + as-is − 1 semana de sobreposição + análise crítica. Imersão: 1 / 2 / 3 / 3 a 4 semanas (administrativa simples; padrão ou multiárea; chão de fábrica; muitos sistemas ou automação). Análise crítica: 1,75 semana com 2 reuniões, +0,5 por lente adicional, +1 a 2 semanas de campo se a trilha depende de dado medido e a coleta não coube na imersão. O campo do mapeamento (visitas, coleta, cronoanálise) é outro: entra na fórmula 4.1. Os dois podem somar. A linha de base é sempre medida na imersão.

## Construção (4.4)
Problem Statement (0,5 sem) + max(to-be + POP; artefato de uso) + ferramentas da trilha que não correm em paralelo. To-be = 60% das semanas de trabalho do as-is. POP = 0,5 sem por fluxo (0,25 com a skill de POP). Artefato pela marcha: 1ª 1 sem; 2ª 2 a 3 sem + 1 de uso assistido; 3ª 3 a 4 sem + 1 de uso assistido; 4ª dimensionada pela CCE.

## Resolução (4.5)
3 a 6 meses, escolhidos na venda. Mês 1: 2 encontros por semana; meses seguintes: quinzenal. Gerente e CS acompanham e não entram no preço.

## Equipe (6.1)
2 consultores ativos como padrão; 3 com artefato na 2ª ou 3ª marcha ou mais de duas frentes de mapeamento (o terceiro entra no projeto todo). Dedicação: 20 h por semana por consultor.

## Rota Sistema e 4ª marcha (6.3 e 6.4)
Sinalizar o risco de 4ª marcha quando o diagnóstico citar integração entre sistemas, migração de dados ou desenvolvimento, e conversar com a CCE antes da proposta. Na rota Sistema, a Exploração funciona como discovery, a Construção vira a especificação (25 dias úteis de referência, até 45 nos complexos) e a parte técnica é dimensionada pela skill `dimensionamento-cce`.

## Ajustes por trilha (5)
Previsível: histórico de defeitos; PFMEA, Plano de Controle, 8D. Enxuto: tempos de operação; cronoanálise, balanceamento e ECRS, SMED. Visível: série histórica; CEP pede 20 a 25 subgrupos, MSA 1 sem, dashboard na 2ª marcha. Fluido: 6 a 12 meses de movimentação; sem histórico a trilha não é viável. Automático: exemplos reais; marcha pelo Câmbio. Sistema: rota Sistema.

## Calibração (9)
Registrar após cada projeto: semanas planejadas e reais por fase, reuniões, tipo de cada fluxo, aditivos e motivo (`scripts/calibrar.py`). Recalibrar a cada 5 projetos a tabela 3.2, a folga e o ritmo. Divergência acima de 20% em dois projetos seguidos: revisar a pontuação antes dos prazos.

## Pontos em aberto (para a Fluxo validar)
- Em qual ponta de uma faixa o provável cai (o exemplo 8.2 usa a ponta alta do artefato).
- Prólotes: 4 consultores no exemplo 8.1, mas a régua prevê 2 ou 3.
- Ritmo para comitê quinzenal (0,5 por semana) não tem linha na régua.
