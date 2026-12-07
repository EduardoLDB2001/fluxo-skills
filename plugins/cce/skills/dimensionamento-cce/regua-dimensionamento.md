# Régua de Dimensionamento — CCE

Regras gerais para transformar o que o gerente levantou em uma faixa de semanas. Os pesos de cada fase ficam em `fatores/` (um arquivo por fase, do F0 ao F6). A estrutura de fases vem do **Baseline de Projeto** do formulário *Dimensionamento Tec* (seção 7). Os fatores vêm do **Perfil da demanda** (seção 6). Os pesos foram calibrados contra os projetos reais de CCE (ver `exemplos/`).

**Fonte da verdade dos números:** `scripts/calcular_faixa.py`. As tabelas de `fatores/` e o script precisam bater. Se mudar um, mude o outro e registre no fim deste arquivo.

**Índice:** Regras de uso · Regras transversais · F0 a F6 · Faixa final · Parar e sinalizar · Calibração · Lacunas · Registro das fontes

---

## Regras de uso (ler antes de dimensionar)

1. **Não inventar fator.** Cada fator tem uma pergunta de sim ou não e o lugar onde ler a resposta (`fatores/`). A linha mais leve só entra com a citação da call (reunião de diagnóstico ou reunião de apresentação do protótipo, com o minuto) que a justifica. Sem citação, vale a linha **mais pesada**, registrada em *Suposições* e, se for o caso, como lacuna para o gerente. Uma empresa júnior erra muito mais para menos do que para mais.
2. **Toda linha tem três valores: mínimo / central / máximo.** O mínimo é o cenário "tudo dá certo", o central é o que costuma acontecer em CCE e o máximo é "os riscos aparecem".
3. **F0 primeiro, depois somar fase a fase, na ordem F1 a F6.** O F0 não soma semanas: rejeita o projeto ou para para o revisor de CCE. As fases são sequenciais na régua, mesmo quando na prática se sobrepõem um pouco. A sobreposição é a folga natural do time.
4. **Rodar o script para fechar a conta.** Não somar de cabeça.
5. **Casos de fronteira** (o projeto encaixa em duas linhas): `regra-fronteira-e-faixa.md`.

---

## Regras transversais

### Os pesos assumem um time e um template de partida (**[aberto]** para a CCE)
Os pesos foram calibrados para uma dupla de empresa júnior com **cerca de 20 horas por semana somadas**, sprints de 2 semanas e um monorepo de partida (Next.js + Expo + Prisma + autenticação pronta). A CCE declara outra equipe (1 gerente, 2 a 3 devs, 1 a 2 designers, ~2 h/dia por projeto) e está montando o monorepo novo (Frank). **O Frank valida durações e margens**; até lá, tratar a faixa como baseline. Sem multiplicador por ferramenta.

### O que o template já entrega (não soma prazo) — **[aberto]** conferir com o monorepo de CCE
No template de partida: login por e-mail e senha, recuperação de senha, login com Google, envio de e-mail, upload de arquivo, estrutura de API e painel admin básico. Quando uma "integração" é uma dessas, ela entra como `template` (0 semanas). Vale para a CCE só quando o monorepo novo entregar o mesmo.

### Formato conta por código separado, não por tela
Um painel admin dentro do mesmo app web **não** é um formato a mais. Um app nativo + um painel web **são** dois formatos (dois códigos, duas publicações). Desde 22/10/2026, cada fluxo recebe o fator do código em que existe; o formato extra só pesa nos fluxos com tela nos dois códigos (`fatores/F3-desenvolvimento.md`, 3.2).

### Semanas off e garantia ficam fora da régua
- **Semanas off** (férias, provas, recesso de fim de ano, julho) entram por calendário, somadas depois da faixa. No histórico, de 1 a 3 por projeto.
- **Garantia de 90 dias** é gratuita e não entra no prazo (vale para o escopo da proposta).

---

## F0 a F6 — os fatores

Desde a revisão de 20/10/2026, cada fase tem o seu arquivo em `fatores/`, com a pergunta de sim ou não, o que procurar nas calls, o que fazer sem resposta e a tabela de pesos. **Os pesos estão lá, não aqui.**

| Fase | Arquivo | Campos do JSON |
|---|---|---|
| F0 Viabilidade (não soma semanas) | `fatores/F0-viabilidade.md` | bloco `"f0"`: `stack_exigida_fora_da_lista`, `sla_ou_sustentacao` (🚫 rejeitam); `multa_por_atraso`, `feature_sem_referencia_nem_doc`, `hardware` (🚩 param); `infra_cliente_sem_acesso` (condição de escopo: F5 zerado, sem garantia de 90 dias); `prazo_exigido_semanas` (número ou `null`, comparado com o otimista depois da conta) |
| F1 Imersão, refinamento e setup | `fatores/F1-imersao-setup.md` | `demanda_pouco_detalhada`, `stack_fora_template`, `atipico` |
| F2 Acesso e multitenancy | `fatores/F2-acesso-multitenancy.md` | `niveis_acesso` (`nenhum`, `1`, `2-5-poucas`, `2-5-grandes`, `6+`), `multitenancy` (`nao`, `separado`, `isolado`, `instancias`) |
| F3 Desenvolvimento | `fatores/F3-desenvolvimento.md` | `fluxos_comuns`, `fluxos_simples`, `fluxos_rn_especifica`, `features_atipicas`, `formatos` (`web`, `pwa`, `app`), `fluxos_por_formato` (só com mais de um formato), `dependencia_dados`, `offline` (`nao`, `local`, `sync`), `volume_alto` |
| F3 Integrações | `fatores/F3-integracoes.md` | `integracoes` (lista de `template`, `uni_doc`, `bi_doc`, `uni_sem_doc`, `bi_sem_doc`, `sem_api`; `[]` se não houver) |
| F4 Testes com o cliente | `fatores/F4-testes.md` | `rn_critica` |
| F5 Deploy | `fatores/F5-deploy.md` | `deploy_infra_cliente` |
| F6 Publicação nas lojas | `fatores/F6-lojas.md` | `lojas` (`nao`, `normal`, `sensivel`) |

Opcionais: `projeto`, `lacunas_transcricao`, `transcricao` (ver *Faixa final*) e `jornadas_a_confirmar` (jornadas sem citação do cliente: ficam fora da conta, e o script mostra quanto somariam). **Nenhum outro campo tem padrão:** campo ausente, valor desconhecido ou campo removido (`claude_code`, `cliente_pouca_disponibilidade`) faz o script parar com a lista do que corrigir.

**Decisões em aberto** (`fatores/README.md`): D1 formato extra, D2 pesos que a reunião mandou aumentar, D3 margem de segurança, D4 teto de fase, D5 Postgres por causa do offline, D6 peso do fluxo simples. Até a área técnica decidir, o script usa o valor provisório, marcado com o código da decisão nas constantes.

---

## Faixa final

Sem buffer percentual (removido em 17/10/2026: o efeito era desprezível e o risco já está no intervalo de cada linha).

| Cenário | Conta | Para que serve |
|---|---|---|
| **Otimista (piso)** | soma dos mínimos | Nunca vender abaixo disto. Só se chega nele com escopo congelado e cliente rápido |
| **Provável (recomendado)** | soma dos centrais | O valor para a proposta |
| **Conservador (teto de risco)** | soma dos máximos | O que acontece se os riscos listados se confirmarem |

- **Arredondamento:** semanas sempre para cima. A **recomendação de venda** é o provável arredondado para cima até fechar sprints inteiras (número par de semanas).
- **Lacunas da transcrição** (`"lacunas_transcricao"` no JSON): a venda é a conta com elas no valor mais pesado. O script mostra com "+" quantas semanas dessa venda dependem delas ("14 = 12 + 2 que dependem da transcrição"), também em sprints inteiras (`leitura-transcricoes.md`, Passo 6).
- **Jornadas a confirmar** (`"jornadas_a_confirmar"`): fora da faixa. O script mostra numa linha à parte quantas semanas somariam e qual seria a venda com elas.
- **Depois somar as semanas off** do calendário.

---

## Parar e sinalizar (a skill não decide sozinha)

- 🚫 Critério de rejeição do F0 (stack exigida fora da lista, SLA ou sustentação) → não dimensionar e gerar o documento de rejeição (`fatores/F0-viabilidade.md`).
- 🚩 Critério de parada do F0: multa por atraso, feature sem referência **e** sem documentação, hardware, multitenancy com regra diferente por tenant (`instancias`), integração com sistema sem API (`sem_api`), prazo exigido abaixo do otimista (conferido depois da conta, com análise de entrega parcial; o prazo total não muda).
- ⚠️ Demanda pouco detalhada → recomendar discovery antes da proposta (`fatores/F1-imersao-setup.md`, 1.2).
- ⚠️ Dependência de dados → chamar a coordenação responsável por dados (a definir) para avaliar se precisa de engenharia de dados.
- ⚠️ Provável acima de **26 semanas** → fora da faixa calibrada (ver Calibração). Validar com o revisor de CCE e considerar quebrar em fases ou contratos.
- ⚠️ Cliente Enterprise ou Grande com regras de deploy e restrição de stack → envolver o revisor de CCE antes da proposta.
- ⚠️ Teto de fase passado (F1, F2 ou F4 acima de 4 semanas): a soma é mantida, não cortada (D4, provisório).

---

## Calibração dos casos de referência (**não é calibração de CCE**)

Rodando a régua sobre os projetos reais (detalhes em `exemplos/`):

| Projeto | Otimista | Provável | Conservador | Vendido | Realizado / situação | Leitura |
|---|---|---|---|---|---|---|
| Projeto A | 9 | 12 | 16 | 12 (+1 off) | No prazo, finalizando | ✅ Provável = vendido |
| Projeto D | 13 | 18 | 23 | 18 (+3 off) | Em execução, sem atraso (47,6% do prazo) | ✅ Recomendação = vendido |
| Projeto C | 13 | 18 | 24 | 11 (+2 off) | ~14 semanas, atrasou, testes não terminados | ⚠️ Vendido abaixo do piso → atrasou. Régua ~3 semanas acima do real |
| Projeto B | 10 | 13 → **14** | 20 | 12 (+1 off) | Em execução (45% do prazo), com Claude Code | ⚠️ Vendido entre o piso e o provável. O motor e a tela andaram mais rápido que a régua; conferir no fim (23/11/2026) |
| Projeto E | — | — | — | 34 | Em execução | Sem ficha técnica; não calibrado |
| Projeto F | — | — | — | 38 (+3 off) | Em execução | Sem ficha técnica; não calibrado |
| Projeto I | 11 | 15 → **16** | 20 | ~14 (estimado pelo valor do contrato, a confirmar) | Em execução; realizado não medido | ⚠️ Antes de 23/11/2026 a régua dava 19 (vender 20): jornadas pequenas como fluxo comum. Com o fluxo simples, +14% sobre o vendido estimado. Conferir no fim (decide o D6) |
| Projeto H | 10 | 13 → **14** | 20 | Em negociação (gerente falou "2 a 3 meses" na reunião de apresentação do protótipo) | Primeiro dimensionado pelas transcrições | ⚠️ "2 meses" fica abaixo do piso; "3 meses" bate com a venda sem as lacunas (12). Conferir no fim |

Leituras:
- **Projetos pequenos e médios (até ~20 semanas):** a régua acerta ou fica um pouco acima. É intencional que erre para cima.
- **Granularidade da leitura das calls (23/11/2026):** a leitura das transcrições quebra o produto em jornadas mais finas do que a contagem dos projetos calibrados, que vinha das tasks do Notion. Um guia com mapa contou 4 fluxos no Projeto A e 9 no Projeto I. Daí o fluxo simples (D6) e a regra de contar a mesma jornada como no precedente.
- **Viés conhecido:** quando o time aproveita bem o template, setup e login andam juntos e mais rápido (Projeto C fez os dois em 2 semanas). A régua não desconta isso automaticamente.
- **Claude Code:** não há fator na régua desde 20/10/2026. Se o ganho da ferramenta for real, ele aparece nos realizados dos próximos projetos e entra pelos pesos, com dado medido.
- **Projetos grandes (Projetos E, F, 30+ semanas):** sem dados de ficha, a régua **não está calibrada** para eles. Por isso o alerta acima de 26 semanas.

---

## Lacunas

- **Amostra pequena:** 5 projetos com dados, 3 ainda em execução (B, D e I). Os pesos são um ponto de partida, não uma regressão.
- **Contagem de fluxos dos projetos antigos é estimada** a partir das tasks do Notion (marcada como palpite nos exemplos).
- **Leitura das transcrições ainda não calibrada:** "fluxo = jornada descrita pelo cliente" e "só conta o que o cliente confirmou" (`leitura-transcricoes.md`) não foram conferidas contra um projeto terminado. O Projeto H é o primeiro dimensionado assim (`exemplos/projeto-h.md`).
- **A "Régua de Dimensionamento" citada no formulário é uma subpágina do Notion** que não veio no PDF. Se ela tiver números diferentes, ela vence e este arquivo precisa ser atualizado.
- **Retrospectivas quase sempre vazias:** as causas de atraso não estão registradas.

---

## Registro das fontes

Alterações desta versão: `CHANGELOG.md`.
