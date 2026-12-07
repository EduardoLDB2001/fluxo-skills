# Fatores de dimensionamento — CCE

Um arquivo por fator, na ordem em que a skill aplica. Substituem as seções F1 a F6 de `regua-dimensionamento.md` e criam o F0. Os termos em **negrito** estão definidos em `glossario.md`, que vale para todos os arquivos. Se um arquivo e o glossário divergirem, vale o glossário.

Origem: reunião "Validação Skill CCE" (20/10/2026) e análise do LLM Council (21/10/2026).

| Arquivo | Fase | O que decide |
|---|---|---|
| `glossario.md` | — | Definição única de cada termo |
| `F0-viabilidade.md` | Antes de tudo (o prazo exigido, depois da conta) | Se o projeto é rejeitado, para para consulta ou segue com condição de escopo |
| `F1-imersao-setup.md` | F1 | Imersão, refinamento, setup e o alerta de discovery |
| `F2-acesso-multitenancy.md` | F2 | Níveis de acesso (F2a) e multitenancy (F2b), em tabelas separadas |
| `F3-desenvolvimento.md` | F3 | Fluxos, formato e extras (dados, offline, volume) |
| `F3-integracoes.md` | F3 | Integrações, separadas dos fluxos |
| `F4-testes.md` | F4 | Testes com o cliente |
| `F5-deploy.md` | F5 | Deploy |
| `F6-lojas.md` | F6 | Publicação nas lojas |

---

## Como cada critério está escrito

Todo critério segue o mesmo formato, para que o Claude não precise interpretar adjetivo:

| Campo | O que é |
|---|---|
| **Pergunta** | Sim ou não. Nunca "muito", "pouco", "grande" |
| **Onde ler** | O que procurar nas calls (reunião de diagnóstico e reunião de apresentação do protótipo) para responder |
| **Sem resposta** | O que fazer quando as calls não respondem. Quase sempre: linha mais pesada + lacuna para o gerente |

**Regra de citação:** a skill só escolhe a linha mais leve quando consegue citar o trecho da call (com o minuto) que a justifica. Sem citação, vai para a linha mais pesada.

**Regra de campo vazio:** nenhum fator tem valor padrão. Se um campo do JSON não foi preenchido, a conta não roda (ajuste pendente no `calcular_faixa.py`).

---

## Marcações usadas nos arquivos

| Marca | Significa |
|---|---|
| ✅ **Decisão de base** | Decidido na reunião de validação |
| ✅ **Revisão técnica** | Orientação técnica posterior à decisão de base (F0, itens 0.2 e 0.3; F5) |
| 🔎 **Proposta** | Sugerido pelo Council, ainda não validado pela área técnica. Revisar com Augusto e Frank |
| ⏳ **D1 … D6** | Decisão em aberto: o número ou a regra depende do time. Até decidir, a skill usa o valor indicado como *provisório* |

**Como a skill trata uma 🔎 Proposta enquanto não é validada:**
- Se a proposta **define um critério** (uma pergunta, um limite, o que entra em cada linha), a skill já usa.
- Se a proposta **muda um peso** (um número da tabela), a skill usa o valor de **"Até validar"**, que é sempre o valor atual.

## Decisões em aberto

| # | Decisão | Onde aparece | Provisório até decidir |
|---|---|---|---|
| **D1** | "Formato extra pelo menos 1,2" é **+0,2 por formato extra** (app + web = 1,4) ou **×1,2 sobre o fator** (app + web = 1,44)? Desde 22/10/2026 vale só para fluxos `compartilhado` (com tela em mais de um código) | `F3-desenvolvimento.md` | +0,2 por formato extra |
| **D2** | Novos valores para as linhas que a reunião mandou aumentar sem dizer quanto: "2 a 5 com grandes diferenças" (F2a), "isolado" (F2b), "RN crítica" (F4) e central/máximo do `bi_sem_doc` (mínimo já é 4) | `F2-acesso-multitenancy.md`, `F4-testes.md`, `F3-integracoes.md` | Valores atuais, com sugestão ao lado |
| **D3** | Margem de segurança ("gordura") explícita: percentual sobre o F3, sobre o total, ou embutida nos centrais? Quanto? | `F3-desenvolvimento.md` | Sem margem extra (como hoje) e aviso na resposta |
| **D4** | Quando a soma de uma fase passa do teto: **manter a soma e marcar ⚠️** ou **parar** para o revisor de CCE? | `F1`, `F2`, `F4` | Manter a soma e marcar ⚠️ (não cortar) |
| **D5** | Offline com sincronização exige Postgres (não MongoDB). Isso **soma como stack fora do template** no F1, ou é só premissa da Sprint de Refino? | `F0-viabilidade.md`, `F1-imersao-setup.md`, `F3-desenvolvimento.md` | Só premissa, sem peso no F1 |
| **D6** | Peso do **fluxo simples** (jornada pequena: favoritos, avisos, roteiro curado). Veio da crítica do revisor de CCE de 17/11/2026 e do Projeto A, sem horas medidas. Conferir com o realizado do Projeto I | `F3-desenvolvimento.md`, 3.1 | 0,25 / 0,5 / 0,75 semana |

## O que ainda não foi feito

- `calcular_faixa.py` já segue estes arquivos (21/10/2026). O F0 está no bloco `"f0"` do JSON. Nenhum campo tem padrão. As decisões D1–D6 estão nas constantes marcadas com `D1`…`D6`.
- `SKILL.md`, `regua-dimensionamento.md`, `leitura-transcricoes.md` e `insumos-e-perguntas.md` já apontam para cá. Desde a V2-Inov (22/10/2026), a coluna *Onde ler* de cada fator aponta para as calls, não para a PRD. `regra-fronteira-e-faixa.md` foi revisto em 22/10/2026 (sem negociação de prazo, F2 de 2 a 5, cortes com os pesos atuais).
- **Teste de concordância** (🔎 Proposta): antes de adotar, aplicar estes critérios aos Projetos A, B, C e D com 2 gerentes e o Claude, sem um ver a classificação do outro, e conferir onde divergem.
