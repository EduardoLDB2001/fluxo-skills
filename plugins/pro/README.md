# Plugin `pro` (processos)

Skills da coordenação PRO da Fluxo. Pensadas como uma cadeia que segue o playbook comercial (três reuniões: Diagnóstico, Aprofundamento e ROI, Proposta), mas **cada skill roda sozinha** se você já tiver a entrada dela.

Versão do plugin: `2026.1215.6` (régua v1.2). Alterações em [`CHANGELOG.md`](CHANGELOG.md).

## Ordem de uso

```
Diagnóstico ──► 1 dimensionamento-pro ──► [revisão do coordenador de negócios]
                     │
                     ▼
              2 calculadora-roi-pro ──► Aprofundamento e ROI ──► [premissas aceitas; se o recorte mudou, volta ao 1]
                     │
                     ▼
              3 precificacao-pro ──► [revisão do preço] ──► (opcional) calculadora-roi-pro com preço (payback)
                     │
                     ▼
              4 proposta-pro ──► [revisão do coordenador de negócios] ──► Proposta
```

O preço só é calculado depois que o dimensionamento é apresentado, recebe feedback e a versão final é aprovada. A `precificacao-pro` se recusa a rodar sem `--dimensionamento-aprovado`. Toda skill termina dizendo o próximo passo, a próxima skill e o que precisa estar pronto antes dela.

| # | Skill | Antes de rodar | Saída | Próximo passo |
|---|---|---|---|---|
| 1 | `dimensionamento-pro` | Pacote do diagnóstico (transcrição, ficha ou anotações). Rota Sistema: dimensionamento da CCE | `Dimensionamento PRO - <cliente>.md`, `Estrutura da proposta - <cliente>.md`, `resultado.json` e, na rota Sistema, `Briefing para a CCE` | Revisão do coordenador de negócios; depois a opção A (`calculadora-roi-pro`) ou, com tudo validado, a B (`precificacao-pro`) |
| 2 | `calculadora-roi-pro` | Dimensionamento revisado, premissas de ROI com fonte, custo da dor com a conta aberta | `Calculadora de ROI - <cliente>.html` + roteiro e checklist de recorte do aprofundamento | Reunião de Aprofundamento e ROI; depois a opção A (recorte mudou: `dimensionamento-pro` de novo) ou B (`precificacao-pro`) |
| 3 | `precificacao-pro` | Dimensionamento aprovado: perguntas respondidas, versão final, revisão do coordenador de negócios | `Preço e revisão - <cliente>.md` e o Investimento preenchido na estrutura da proposta | Revisão do preço; depois a opção A (`calculadora-roi-pro` com preço, para o payback) e a B (`proposta-pro`) |
| 4 | `proposta-pro` | Estrutura com Investimento preenchido, Problem Statement e custo da dor, decisor e data de retorno | `.pptx` (até 13 slides, com notas do apresentador); PDF só sob pedido | Revisão do coordenador de negócios; Proposta ao decisor; ajuste de escopo volta ao 1 e ao 3; handover para o CS |

Fora da cadeia: `dimensionamento-pro/scripts/calibrar.py` compara planejado × real por projeto (alerta com desvio acima de 20% em dois projetos seguidos; recalibrar com 5 projetos).

## Rodar os exemplos (conferência antes de um PR)

Rode da pasta `plugins/pro/skills`. Os exemplos são fictícios.

```
python3 dimensionamento-pro/scripts/calcular.py dimensionamento-pro/exemplos/caso-regressao-embalagens.json --saida /tmp/pro
python3 precificacao-pro/scripts/precificar.py /tmp/pro/resultado.json --dimensionamento-aprovado --saida /tmp/pro \
  --estrutura "/tmp/pro/Estrutura da proposta - Fábrica de embalagens fictício.md"
python3 calculadora-roi-pro/scripts/gerar_roi.py calculadora-roi-pro/exemplos/compras-pme-ficticio.json /tmp/pro/roi.html
python3 proposta-pro/scripts/validar_proposta.py "/tmp/pro/Estrutura da proposta - Fábrica de embalagens fictício.md"
```

Caso de regressão do dimensionamento (régua v1.2, 2 consultores): **8 semanas de Exploração + 6 de Construção** no cenário provável (otimista 7 + 4, conservador 9 + 6). Se esse número mudar sem mudança de régua, algo quebrou. O `validar_proposta.py` roda sem `-I` (importa módulo vizinho).

## Regras que valem para todas as skills

- A régua v1.2 e o playbook são a fonte de verdade. As skills não criam regra própria: o que a régua não diz é perguntado ao usuário, não inventado.
- Piso de R$ 900 por consultor por semana, piso real (desconto não leva abaixo). Margem opcional somada sobre o piso, recomendada em 10%.
- Resolução entra com 1,5 consultor-equivalente no mês 1 e 0,75 nos demais, como na régua.
- Arredondamentos: prazo contratual para cima em semanas inteiras; cada mensalidade e cada preço para cima em R$ 100; parcela para cima em R$ 10.
- Nenhuma skill cita cliente de outros projetos, origem da régua ou nomes de pessoas da Artefato nas saídas para o cliente.
- Linguajar do cliente: as skills aprendem os termos da transcrição e os usam em todas as saídas voltadas a ele.

## Ainda não construído

Pré-diagnóstico (playbook, slide 8) e scorecard de qualificação (slides 15 e 16).
