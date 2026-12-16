---
name: "precificacao-pro"
description: "Calcula o preço das três opções de PRO (Fluxo) pela régua e monta a revisão do coordenador de negócios, só depois que o dimensionamento foi validado. Entrada: resultado.json da skill dimensionamento-pro. Use quando pedirem preço, as três opções, parcelamento, ou a revisão do coordenador de negócios antes da proposta."
---

# precificacao-pro (v1.0, 2026-12-15)

Segunda etapa depois do dimensionamento. **O preço só vem depois da validação do dimensionamento**: primeiro o dimensionamento é apresentado com as perguntas em aberto, passa por rodadas de feedback e esclarecimento, e só então o preço é calculado com a versão final aprovada.

**Papéis:** o gerente conduz as reuniões e entrega o pacote; o **coordenador de negócios** roda as skills, define o preço e **revisa a proposta**. Nenhuma proposta sai sem a revisão do coordenador de negócios. O coordenador de CS entra no handover.

## Procedimento
1. Confirmar com o usuário que o dimensionamento foi validado (perguntas respondidas, versão aprovada, revisão do coordenador de negócios). Sem isso, não calcular e dizer o que falta.
2. Rodar `python3 scripts/precificar.py resultado.json --dimensionamento-aprovado --saida <pasta> --estrutura "Estrutura da proposta - <cliente>.md"`. O script escreve `Preço e revisão - <cliente>.md` e preenche o Investimento da estrutura da proposta. Nunca somar de cabeça.
3. Entregar o arquivo e dizer, em poucas linhas: as três opções e o prazo, o que está fora da faixa de R$ 25 a 45 mil (se estiver) e o que o coordenador de negócios precisa revisar (checklist do arquivo).
4. Ao fim, lembrar de marcar a data da próxima reunião (a proposta) e de que a proposta só é apresentada ao decisor.

## Regras (régua v1.2, `references/regua-preco.md`)
- Preço da fase = consultores ativos × semanas contratuais × valor por consultor por semana. Só contam os consultores ativos; gerente e CS ficam fora.
- Exploração avulsa: valor semana **+50%**. Exploração + Construção: valor da semana, sem acréscimo. Resolução: 1,5 consultor-equivalente no mês 1 e 0,75 nos demais, igual para 2 ou 3 consultores.
- Cada preço sobe para cima em múltiplos de R$ 100. Parcelas iguais = meses de execução + 1.
- **Valor por semana: R$ 1.500 (deck final), aberto.** A régua e o playbook trazem R$ 900. O parâmetro `valor_consultor_semana` muda sem mexer no código. Marcar sempre como [aberto] até a coordenação confirmar.
- Desconto: primeiro trocar o escopo; depois balancear parcelas e desconto. Todo desconto passa pelo coordenador de negócios. Não usar a régua de R$ 5 mil por mês.
- Rota Sistema: o preço do sistema é da CCE (Conta Fluxo) e não entra na conta de PRO.
- Não inventar regra: o que a régua não diz fica [aberto] no arquivo.
