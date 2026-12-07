# Regra de fronteira e cortes da faixa

Vale quando um fator não cai claramente numa linha da régua. Não substitui a régua: resolve só o empate e sempre deixa rastro para a revisão do revisor de CCE.

Prazo pedido pelo cliente **não** se negocia aqui (a negociação de prazo saiu em 17/10/2026): vai no bloco `"f0"` como `prazo_exigido_semanas`, e prazo abaixo do otimista deixa o projeto 🚩 parado no F0 (`fatores/F0-viabilidade.md`). O que se negocia é o **escopo**, pela tabela da seção 6.

---

## 1. Direção padrão: sempre para o lado mais pesado

Na CCE a direção é **uma só: para cima** (**[inferido]**; a CCE ainda não tem projetos acompanhados para confirmar). Nos casos de referência, o erro foi vender para menos:
- Projeto C: vendido 11, realizado ~14 e com testes por terminar.
- Projeto A: a proposta original tinha 14 sprints e virou um MVP de 6. Deu certo porque o **escopo** foi cortado, não o prazo.
- Projeto B: o prazo encolheu de 4 para 2–3 meses enquanto o escopo crescia. O hand-off registrou que "não se sustenta com só 1 dev".

## 2. Ordem de decisão

Sempre nesta ordem. Só passa ao passo seguinte se o anterior não resolver.

**Passo 1 — Precedente.** Procurar em `exemplos/` um projeto com o mesmo formato e um número parecido de fluxos e níveis de acesso. Se achar, usar a classificação que ele usou para o fator em dúvida e registrar qual foi.

**Passo 2 — Linha mais pesada.** Sem precedente, escolher a linha de cima da régua. Registrar.

**Passo 3 — Meio-termo de 0,5 semana.** É **alternativa** ao passo 2, nunca acréscimo. Usar quando as duas condições valem:
- subir de linha custa 1 semana ou mais no central, **e**
- o projeto encosta na linha de cima por um único critério e por pouco (ex.: 2 perfis com poucas diferenças, mas um deles tem uma única tela de aprovação).

**Passo 4 — Parar e marcar para revisão**, nos casos dos Guardrails (seção 5).

## 3. Tipos de fronteira conhecidos

| # | Situação | Exemplo | O que fazer |
|---|---|---|---|
| 1 | Fluxo comum ou RN específica? | Cadastro com validação de CPF e CNPJ | Comum. RN específica é regra **do cliente** que precisa de documento (fórmula, tabela, norma). Validação padrão de mercado é comum |
| 2 | Poucas ou grandes diferenças entre perfis? | Admin e usuário, em que o admin só vê um menu a mais | Poucas. Telas próprias, regras próprias ou aprovação de cadastro = grandes |
| 3 | PWA ou app? | "Quero que instale no celular" | Se não precisa de loja nem de recurso nativo pesado (Bluetooth, segundo plano) → PWA. Na dúvida → app |
| 4 | Serviço de mercado ou sistema do cliente? | "Tem API, o TI de lá passa" | Produto vendido para qualquer empresa, com API pública = mercado. Sistema que só o cliente usa, ou dúvida = sistema do cliente (peso fixo, sem pedir link) |
| 5 | Atípico ou só setor incomum? | App de agenda para criadores de abelhas | Setor incomum com produto comum = **não** atípico. Atípico é o *produto* sem benchmark |
| 6 | Mesmo formato ou formato extra? | Painel admin | Mesmo código web = mesmo formato. Código separado (ex.: app nativo + painel web) = extra, mas o extra só pesa nos fluxos com tela nos dois códigos (`compartilhado`). Na dúvida sobre onde o fluxo vive → `compartilhado` |
| 7 | RN específica ou fluxo comum? | Relatório em PDF e Word num template fixo | Comum. Não usar a fronteira: template fixo e exportação estão decididos em `fatores/F3-desenvolvimento.md` (Passo 3). A fronteira só vale quando as perguntas do fator não decidem |
| 8 | Dependência de dados ou integração? | "Importar a tabela nutricional pública" | Dado estático importado uma vez ou atualizado à mão = dependência de dados. Consulta automática a um serviço = integração |

## 4. Comentário obrigatório

Toda vez que esta regra mexer no dimensionamento, sai um comentário de **duas linhas** em *Observações*:

```
[Fase] [fator]: [linha de origem] → [linha final] ([+X] semana no central)
Motivo: [qual fronteira e por que a regra decidiu assim]
```

Exemplos:

```
F2 níveis de acesso: 2 a 5 com poucas diferenças → 2 a 5 com grandes diferenças (+1)
Motivo: são 3 perfis, mas o profissional tem cadastro com aprovação que bloqueia rotas; precedente Projeto C.

F3 formato: PWA → app nativo (+x0,1 nos fluxos do app, +2,5 de lojas)
Motivo: cliente quer "baixar na loja"; na dúvida entre PWA e app, a régua vai para o mais pesado.

F3 integração ERP: parada, sem valor
Motivo: o cliente disse na call que o sistema dele não tem API e ele quer enviar e receber dados; potencial inviabilidade, a skill não decide.
```

Se a regra não mexeu em nada: `Sem ajustes de fronteira.`

## 5. Guardrails

- **Mover de linha nunca gera "inviável".** Inviabilidade só vem do F0 (🚫 rejeição ou 🚩 parada, `fatores/F0-viabilidade.md`), e a 🚩 sempre vai para o revisor de CCE.
- **Máximo de 3 ajustes de fronteira por projeto.** No quarto, parar e marcar o projeto inteiro para revisão (é sinal de que a demanda está mal levantada, não de que o projeto está na fronteira).
- **Não contar duas vezes.** O mesmo motivo não entra em dois fatores (ex.: fórmula clínica → RN específica, não também "atípico"). A RN crítica em F4 é permitida porque mede outra coisa: o tempo de teste com o cliente.

---

## 6. Cortes que mais economizam (para a seção "O que cortar")

Ordem de impacto típica:

| Corte | Economia típica (central) |
|---|---|
| Publicar como PWA em vez de app nas lojas | F6 inteira (2,5 a 3) + fator de formato |
| Tirar o segundo formato (só app ou só web no MVP) | Fluxos `compartilhado` de x1,4 para x1,2 (~15% deles), os fluxos que só existem no código cortado saem junto, + parte do deploy |
| Juntar perfis de usuário (ex.: um "profissional" no lugar de "nutricionista" e "psicólogo") | 0,5 a 1 em F2 |
| Mover fluxos não essenciais para uma fase 2 | 1,25 por fluxo comum e 3 por fluxo com RN específica, vezes o fator do código onde o fluxo vive (x1 a x1,4) |
| Trocar integração automática por importação manual (planilha) no MVP — é o plano B obrigatório de toda integração com sistema do cliente | 0,5 (`uni_doc`) a 4 (`bi_sem_doc`); se a planilha vier de base externa, soma a dependência de dados (+1,5) |

Sempre recalcular com o script depois do corte. Não subtrair de cabeça.
