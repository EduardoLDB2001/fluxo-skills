# Plugin `pro` (processos)

Skills da coordenação PRO da Fluxo. Pensadas como uma cadeia que segue o playbook comercial (três reuniões: Diagnóstico, Aprofundamento e ROI, Proposta), mas **cada skill roda sozinha** se você já tiver a entrada dela.

Versão do plugin: `2026.1215.1` (régua v1.2). Alterações em [`CHANGELOG.md`](CHANGELOG.md).

## Cadeia

```
Diagnóstico ──► dimensionamento-pro ──► [validação com o cliente e revisão do coordenador de negócios]
                     │ resultado.json                │
                     ├──────────────► calculadora-roi-pro ──► Aprofundamento e ROI
                     │                                 │ premissas aceitas
                     └─(aprovado)──► precificacao-pro ──► proposta-pro ──► Proposta
```

O preço só é calculado depois que o dimensionamento é apresentado, recebe feedback e a versão final é aprovada. A `precificacao-pro` se recusa a rodar sem `--dimensionamento-aprovado`.

| Skill | Entrada | Saída | Quando usar |
|---|---|---|---|
| `dimensionamento-pro` | Transcrição, ficha ou anotações do diagnóstico (convertidas em JSON, ver `references/saida.md`) | `Dimensionamento PRO - <cliente>.md`, `Estrutura da proposta - <cliente>.md`, `resultado.json` e, na rota Sistema, `Briefing para a CCE` | Logo após o Diagnóstico |
| `calculadora-roi-pro` | Premissas de ROI validadas, custo da dor, falas do cliente | `Calculadora de ROI - <cliente>.html` + roteiro e checklist de recorte do aprofundamento | Preparar a reunião de Aprofundamento e ROI |
| `precificacao-pro` | `resultado.json` do dimensionamento aprovado | `Preço e revisão - <cliente>.md` e a seção Investimento preenchida na estrutura da proposta | Depois do dimensionamento validado |
| `proposta-pro` | `Estrutura da proposta - <cliente>.md` | `.pptx` (até 13 slides, com notas do apresentador); PDF só sob pedido | Preparar a reunião de Proposta |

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

- A régua v1.2 e o playbook são a fonte de verdade. As skills não criam regra própria: o que não está nos documentos fica marcado como **[aberto]** na saída.
- Resolução entra com 1,5 consultor-equivalente no mês 1 e 0,75 nos demais, como na régua.
- Arredondamentos: prazo contratual para cima em semanas inteiras; cada mensalidade e cada preço para cima em R$ 100; parcela para cima em R$ 10.
- Nenhuma skill cita cliente de outros projetos, origem da régua ou nomes de pessoas da Artefato nas saídas para o cliente.
- Linguajar do cliente: as skills aprendem os termos da transcrição e os usam em todas as saídas voltadas a ele.

## Pontos em aberto

Estão marcados como **[aberto]** nas saídas e a validar com a Fluxo:

1. **Piso por consultor-semana:** R$ 900 (régua e playbook) × R$ 1.500 (deck final de 11/12). O parâmetro `valor_consultor_semana` vale R$ 1.500 por padrão; `--valor` troca.
2. **Desconto abaixo do piso:** a régua e o playbook não dizem como tratar.
3. **Problem Statement no diagnóstico:** o diagnóstico já deveria gerar o enunciado do problema?
4. **Faixas de redução esperada por trilha** (percentuais do ROI): não existem nos documentos. A calculadora recusa montar a conta sem eles.
5. **Repositório de cases** para alimentar as skills (premissas e benchmarks com fonte).
6. **Arredondamento do exemplo 8.2 da régua:** o exemplo imprime R$ 28.350 (sem arredondar) para 3 consultores; a regra pede arredondar para cima em R$ 100 (R$ 28.400). A skill segue a regra.
7. **Cenário provável:** a régua não diz em qual ponta de uma faixa ele cai; as skills usam a ponta alta de imersão, artefato e campo, como no exemplo 8.2.
8. Com R$ 1.500 por consultor, o exemplo de 3 consultores passa da faixa pré-alinhada de R$ 25 a 45 mil (Exploração e Construção). A `precificacao-pro` avisa.

## Ainda não construído

Pré-diagnóstico (playbook, slide 8) e scorecard de qualificação (slides 15 e 16).
