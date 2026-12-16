---
name: "dimensionamento-pro"
description: "Dimensiona projetos de processos de PRO (Fluxo) pela régua v1.2: fluxos com pontuação de complexidade, trilha, marcha e risco de 4ª marcha, três cenários de prazo por fase, SIPOC, artefatos de uso sugeridos, premissas de ROI e perguntas, a partir do pacote do diagnóstico (transcrição, ficha, anotações, CRM). Não calcula preço: o preço vem depois, na skill precificacao-pro. Use quando o coordenador de negócios pedir para dimensionar ou estimar prazo, ou quando colarem a transcrição de um diagnóstico de PRO."
---

# dimensionamento-pro (v1.2, 2026-12-15)

Transforma o pacote do diagnóstico em **dimensionamento para validar**: prazo por fase em três cenários, fluxos, trilha, marcha, premissas de ROI e perguntas. **Não calcula preço.** O preço só é calculado (`precificacao-pro`) depois que este dimensionamento é apresentado, passa por rodadas de feedback e esclarecimento e a versão final é aprovada.

## Papéis
- **Gerente:** dono da oportunidade; conduz as reuniões e entrega o pacote completo (transcrição, ficha e scorecard, anotações pessoais importantes, card do CRM).
- **Coordenador de negócios:** quem roda esta skill e **revisa** a saída; todo dimensionamento termina com a solicitação de revisão a ele.
- **Coordenador de CS:** entra no handover; dono do Retorno de 60 dias.
Decisão de rota (A padrão, B Sistema, C Exploração primeiro): a skill entrega insumos e sugestão; quem decide é o gerente com o coordenador de negócios.

## Princípios (valem para todas as saídas)
Vender resultado, não ferramenta. Transformar a dor em número, com a conta aberta. Mostrar valor depois da entrega (medição, uso, fidelização). Usar o linguajar do cliente: levantar da transcrição os jargões e termos (`linguajar`) e usá-los em tudo que é voltado a ele.

## Regras de processo
- **Sem transcrição:** avisar que a transcrição da reunião é necessária para o bom funcionamento das skills e que toda reunião deve ser transcrita, mas **não travar** (`transcricao_disponivel: false`).
- **Ao fim de cada reunião, marcar a data da próxima.** Lembrar disso no resumo para o usuário.
- A proposta só é apresentada ao decisor; confirmar que ele está mapeado.
- Nunca inventar número do cliente, fala ou cliente anterior. Premissa sem fonte fica marcada.

## Saídas
1. `Dimensionamento PRO - <cliente>.md`: status, contexto, Problem Statement a validar, trilha, marcha, rota e risco de 4ª marcha, fluxos com pontuação e tipo, SIPOC e fluxo macro, prazo por fase (otimista, provável, conservador), artefatos de uso sugeridos pela trilha e pela marcha, entregáveis, indicadores, premissas de ROI, perguntas que faltaram, pontos em aberto, pedido de revisão ao coordenador de negócios e "preço final em aberto".
2. `Estrutura da proposta - <cliente>.md`: entrada da `proposta-pro`, com o Investimento PENDENTE até a `precificacao-pro`.
3. `Briefing para a CCE - <cliente>.md` (só na rota Sistema).
4. `resultado.json`: entrada da `precificacao-pro` e da `calculadora-roi-pro`.

## Arquivos
| Arquivo | Quando ler |
|---|---|
| `references/leitura.md` | **Sempre, primeiro.** Como ler o pacote e o que inferir sem perguntar |
| `references/problem-statement.md` | Sempre. As 4 perguntas, com status |
| `references/criterios.md` | Sempre. Imersão, trilha e lente, câmbio, rota, consultores |
| `references/regua.md` | Régua v1.2: fórmulas, tabelas, calibração |
| `references/saida.md` | Contrato do JSON de entrada |
| `scripts/calcular.py` | Sempre (nunca somar de cabeça) |
| `scripts/calibrar.py` | Quando houver planejado × real de projetos concluídos |
| `exemplos/*.json` | Modelos e testes (baseline v1.2: regressão 8 + 6 semanas provável) |

## Procedimento
1. **Ler o pacote** (`leitura.md`): separar [confirmado], [declarado], [inferido] e o que não foi informado (status `aberto`).
2. **Problem Statement** (`problem-statement.md`): em aberto não trava; vira pergunta. "Quanto custa hoje" em aberto deixa o status 🚩 e a proposta não sai.
3. **Fluxos:** início, fim, dono, atividades, áreas, sistemas, dado faltante; pontuar pelos quatro fatores; "só levantamento" à parte. Sem dado para pontuar, usar "média" e marcar como premissa. Citados e despriorizados viram `fluxos_opcionais`.
4. **Trilha** (uma principal; lentes adicionais +0,5 semana cada) e **marcha** do Câmbio; **risco de 4ª marcha** (integração, migração de dados ou desenvolvimento citados).
5. **Premissas de ROI** (`premissas_roi`): horas, pessoas, custo da hora, erros, multas, cada uma com fonte (cliente disse, estimativa ou benchmark).
6. **Rota Sistema:** preencher `sistema`, gerar o `Briefing para a CCE`, chamar `dimensionamento-cce`, copiar faixa e preço provisório para `cce_dimensionamento`. Prazo e preço do sistema são da CCE.
7. **Rodar** `python3 scripts/calcular.py entrada.json --saida <pasta>` e, se houver a `proposta-pro`, o validador dela. Corrigir até não haver ERRO.
8. **Mostrar os documentos no chat:** colar o conteúdo completo do `Dimensionamento PRO - <cliente>.md` e da `Estrutura da proposta - <cliente>.md` (e do `Briefing para a CCE`, se houver) na resposta, em markdown, para o usuário ler sem abrir arquivo; os arquivos seguem como anexo. Depois, **responder no chat**, curto: status; trilha, marcha, risco de 4ª; prazo provável (e o intervalo); até 5 perguntas; o que o coordenador de negócios precisa revisar; próxima data a marcar; e o **próximo passo** (seção abaixo).

## Calibração
Registrar planejado × real após cada projeto e recalibrar a cada 5 (`regua.md`, `scripts/calibrar.py`).

## Próximo passo (dizer sempre ao final da resposta)
Ao entregar, diga sempre qual é o próximo passo, qual a próxima skill e o que precisa estar pronto antes de rodá-la. Ordem do fluxo: `dimensionamento-pro` → `calculadora-roi-pro` → reunião de Aprofundamento e ROI → `precificacao-pro` → `proposta-pro` → reunião de Proposta.
- **Antes de seguir:** o coordenador de negócios revisa este dimensionamento e as premissas de ROI, e o gerente marca a data do aprofundamento. Rota Sistema: antes de qualquer outra skill, rodar `dimensionamento-cce` e copiar a faixa e o preço provisório para `cce_dimensionamento`; sem isso o status fica bloqueado.
- **Opção A, preparar o aprofundamento (caminho normal):** `calculadora-roi-pro`. Precisa de: este dimensionamento revisado, premissas de ROI com fonte e o custo da dor com a conta aberta.
- **Opção B, depois do aprofundamento (ou se o cliente já validou o dimensionamento):** `precificacao-pro`. Precisa de: perguntas respondidas, versão final aprovada e revisão do coordenador de negócios.
- **Se faltam respostas do diagnóstico:** o gerente responde às perguntas do arquivo e esta skill roda de novo com a entrada atualizada.
