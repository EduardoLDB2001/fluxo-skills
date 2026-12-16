---
name: "precificacao-pro"
description: "Calcula o preço das três opções de PRO (Fluxo) pela régua e monta a revisão do coordenador de negócios, só depois que o dimensionamento foi validado. Entrada: resultado.json da skill dimensionamento-pro. Use quando pedirem preço, as três opções, parcelamento, ou a revisão do coordenador de negócios antes da proposta."
---

# precificacao-pro (v1.1, 2026-12-15)

Segunda etapa depois do dimensionamento. **O preço só vem depois da validação do dimensionamento**: primeiro o dimensionamento é apresentado com as perguntas em aberto, passa por rodadas de feedback e esclarecimento, e só então o preço é calculado com a versão final aprovada.

**Papéis:** o gerente conduz as reuniões e entrega o pacote; o **coordenador de negócios** roda as skills, define o preço e **revisa a proposta**. Nenhuma proposta sai sem a revisão do coordenador de negócios. O coordenador de CS entra no handover.

## Procedimento
1. Confirmar com o usuário que o dimensionamento foi validado (perguntas respondidas, versão aprovada, revisão do coordenador de negócios). Sem isso, não calcular e dizer o que falta.
2. Perguntar ao coordenador de negócios se vai somar margem sobre o piso (recomendado 10%; a decisão é dele e do gerente). Rodar `python3 scripts/precificar.py resultado.json --dimensionamento-aprovado --saida <pasta> --estrutura "Estrutura da proposta - <cliente>.md" [--margem 0.10]`. O script escreve `Preço e revisão - <cliente>.md` e preenche o Investimento da estrutura da proposta. Nunca somar de cabeça.
3. Mostrar no chat o conteúdo completo de `Preço e revisão - <cliente>.md` (o arquivo segue como anexo) e dizer, em poucas linhas: as três opções e o prazo, o que está fora da faixa de R$ 25 a 45 mil (se estiver) e o que o coordenador de negócios precisa revisar (checklist do arquivo).
4. Ao fim, lembrar de marcar a data da próxima reunião (a proposta) e de que a proposta só é apresentada ao decisor.

## Regras (régua v1.2, `references/regua-preco.md`)
- Preço da fase = consultores ativos × semanas contratuais × valor por consultor por semana. Só contam os consultores ativos; gerente e CS ficam fora.
- Exploração avulsa: valor semana **+50%**. Exploração + Construção: valor da semana, sem acréscimo. Resolução: 1,5 consultor-equivalente no mês 1 e 0,75 nos demais, igual para 2 ou 3 consultores.
- Cada preço sobe para cima em múltiplos de R$ 100. Parcelas iguais = meses de execução + 1.
- **Piso: R$ 900 por consultor ativo por semana, e é piso real.** Decisão da coordenação de 15/12/2026: começa com R$ 900; o valor de R$ 1.500 do deck foi descartado. O parâmetro `valor_consultor_semana` (ou `--valor`) pode subir o valor; o script para se o valor efetivo ficar abaixo de R$ 900.
- **Margem:** o coordenador de negócios e o gerente podem somar uma margem a gosto (recomendado 10%) com `--margem`. A margem entra sobre o valor por semana, antes dos arredondamentos.
- Desconto: primeiro trocar o escopo; depois balancear parcelas e desconto. Todo desconto passa pelo coordenador de negócios e **não leva o valor efetivo abaixo do piso**. Não usar a régua de R$ 5 mil por mês.
- Rota Sistema: o preço do sistema é da CCE (Conta Fluxo) e não entra na conta de PRO.
- Não inventar regra: o que a régua não diz, perguntar ao usuário.

## Próximo passo (dizer sempre ao final da resposta)
Ao entregar, diga sempre qual é o próximo passo, qual a próxima skill e o que precisa estar pronto antes de rodá-la. Ordem do fluxo: `dimensionamento-pro` → `calculadora-roi-pro` → reunião de Aprofundamento e ROI → `precificacao-pro` → `proposta-pro` → reunião de Proposta.
- **Antes de seguir:** o coordenador de negócios revisa o preço pelo checklist do arquivo `Preço e revisão`.
- **Opção A (recomendada primeiro): `calculadora-roi-pro` de novo, com o `preco` de cada opção**, para ter o payback. Precisa de: preços calculados e premissas aceitas no aprofundamento.
- **Opção B: `proposta-pro`.** Precisa de: estrutura da proposta com o Investimento preenchido, revisão do coordenador de negócios feita, Problem Statement e custo da dor preenchidos, decisor e data de retorno definidos.
- **Se o cliente pedir mudança de escopo:** `dimensionamento-pro` e depois esta skill de novo.
