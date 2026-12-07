# dimensionamento-cce (v0)

Skill de dimensionamento de CCE (Fluxo), Lê a transcrição da reunião de diagnóstico, documentos do cliente ou o que o gerente explica no chat, e devolve um **markdown** com faixa de semanas, jornadas confirmadas, preço provisório, perguntas para o gerente e mensagem para o revisor de CCE. Esse markdown alimenta a skill de proposta (slides) e o protótipo.

**Estado:** v0. Os pesos são de partida e **não foram calibrados para a CCE**; o Frank valida durações e margens. Decisões em aberto: `SKILL.md` (topo) e `fatores/README.md`.

## Uso
`/dimensionamento-cce`, ou "dimensiona esse projeto" colando a transcrição na íntegra (formatos aceitos em `leitura-transcricoes.md`). Sem transcrição, o gerente explica o projeto no chat e a skill pergunta o que faltar.

## Scripts (Python 3, sem dependências)
| Script | Para quê |
|---|---|
| `scripts/calcular_faixa.py entrada.json` | Só a conta (F0 a F6) |
| `scripts/gerar_md.py proposta.json --saida pasta` | Markdown, status e preço (`scripts/precificacao.json`) |
| `scripts/extrair_branding.py referencia.html\|.pdf\|URL > branding.json` | Cores e fonte do cliente |
| `scripts/gerar_prototipo.py proposta.json --saida pasta --branding branding.json` | Protótipo navegável de alta fidelidade em HTML |
| `scripts/testar_exemplos.py` | Regressão contra os exemplos |
| `scripts/testar_bordas.py` | Casos de borda (parado, vazio, nome com barra, preço) |

Como testar: `TESTE.md`. O que cada arquivo faz: tabela em `SKILL.md`.
