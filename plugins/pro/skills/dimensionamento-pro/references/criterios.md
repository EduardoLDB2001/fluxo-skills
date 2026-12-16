# Critérios de decisão

Os critérios saem do diagnóstico e decidem o prazo desta skill e, depois da validação, o preço (skill `precificacao-pro`).

## 1. Imersão por contexto

| Contexto | Chave | Semanas | O que acontece |
|---|---|---|---|
| Área administrativa simples | `administrativa_simples` | 1 | Kickoff, documentos, 1 ou 2 entrevistas |
| Administrativa padrão ou multiárea | `padrao_multiarea` | 2 | + mapa de sistemas e linha de base |
| Chão de fábrica ou industrial | `industrial` | 3 | + visita e início da coleta em campo |
| Muitos sistemas ou automação | `muitos_sistemas` | 3 a 4 | + levantamento de sistemas e dados |

Como escolher: quantas áreas o processo cruza, se há operação física para observar e quantos sistemas o dado atravessa. Na dúvida entre dois, o mais pesado, marcado [inferido].

## 2. Trilha e lente

O cliente entra pela dor. A frase típica ajuda a reconhecer a trilha; a lente é o olhar da análise crítica.

| Trilha | Frase típica | Lente | Artefato de uso típico | Ferramentas do projeto |
|---|---|---|---|---|
| Previsível | "Cada vez sai de um jeito." | Variabilidade e modos de falha | FMEA vivo, checklist digital com foto | Ishikawa e Pareto, PFMEA, Plano de Controle, Poka-yoke, 8D |
| Enxuto | "Vou ter que contratar." | Desperdício e capacidade | Simulador de capacidade e de escala | VSM, Cronoanálise, Yamazumi, ECRS, SMED e OEE |
| Visível | "Não sei o que está acontecendo." | Medição | Dashboard com cartas de controle | Árvore de indicadores, Linha de base, MSA, CEP, Cp/Cpk |
| Fluido | "Falta, sobra ou atrasa." | Fluxo e nível de serviço | Calculadora de reposição, scorecard de fornecedor | ABC/XYZ, Ponto de pedido, OTIF e SLA, IQF, S&OP |
| Automático | "Tudo é na mão e na planilha." | Padronização e grau de automação | Skills que geram documentos, agente de POPs | SIPOC, BPMN, RACI e POP, Câmbio Fluxo, Skills |
| Sistema | "Quero um sistema que junte tudo." | Requisitos e discovery | Especificação pronta para a CCE | To-be como requisito, Jornada, Histórias, MoSCoW, Protótipo |

- Uma trilha principal; lentes adicionais somam 0,5 semana cada na análise crítica.
- Previsível, Enxuto e Visível dependem de **dado medido**: sem ele, +1 a 2 semanas de campo (`dado_medido: false`).
- Essas ferramentas são do projeto e entram no dimensionamento como o que soma à Construção.

## 3. Câmbio Fluxo: a marcha do artefato

| Marcha | Nome | O que é | Quem entrega | Construção do artefato |
|---|---|---|---|---|
| 1ª | Arranque | Padronizar: POP, RACI, checklist | PRO | 1 semana, validação junto com o POP |
| 2ª | Tração | Automação leve: planilha, Power Query, formulário | PRO | 2 a 3 semanas + 1 de uso assistido |
| 3ª | Aceleração | IA aplicada: skill ou agente no ambiente do cliente | PRO | 3 a 4 semanas + 1 de uso assistido |
| 4ª | Cruzeiro | Sistema: integração e software | PRO + CCE (Conta Fluxo) | A CCE dimensiona; rota Sistema |

Como escolher a marcha:
1. O processo está padronizado (todos fazem igual, existe passo a passo, o resultado não depende de quem faz)? **Não → 1ª marcha**, mesmo que o cliente peça mais. Ninguém arranca em quarta.
2. Padronizado e o trabalho é repetitivo, de tabela, sem julgamento → **2ª**.
3. Padronizado e o trabalho é de texto, documento ou consulta a regras → **3ª**.
4. Padronizado, cruza várias áreas ou sistemas, volume alto, precisa de integração → **4ª**, com a CCE.

O artefato corre em paralelo ao to-be; só o que passa do to-be soma ao prazo.

## 4. Rota

- **Padrão:** trilhas Previsível, Enxuto, Visível, Fluido e Automático, até a 3ª marcha. PRO lidera; a CCE só entra por remanejo interno.
- **Sistema:** trilha Sistema ou 4ª marcha, quando a necessidade de software é óbvia desde a primeira reunião. A CCE participa da negociação e dimensiona a construção do sistema antes de a proposta sair: esta skill gera o `Briefing para a CCE`, a skill `dimensionamento-cce` devolve semanas (3 cenários) e preço provisório, e o resultado entra em `cce_dimensionamento`. A Construção de PRO é a especificação (25 a 45 dias úteis). O cliente vê um contrato só (Conta Fluxo).

## 5. Consultores executores e meses de Resolução
Inferidos pela skill (ver `leitura.md`), com a justificativa no dimensionamento, e confirmados pelo consultor depois. Não são perguntas que travam.
