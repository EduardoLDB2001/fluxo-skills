# F0 — Viabilidade (critérios de exclusão)

Antes de dimensionar, a skill confere se o projeto é viável. Projeto que cai em critério de rejeição **não é dimensionado**: a skill para, não gasta tokens com F1 a F6 e **gera um documento de rejeição** (`[Rejeição CCE] {projeto}.md`) com o motivo, para o gerente explicar ao cliente e o revisor de CCE auditar.

Fonte dos critérios: reunião "Skill Dimensionamento CCE" de 01/12/2026 (Augusto, Eduardo, Pimentel). Os critérios abaixo são a **primeira versão**; o feedback do revisor de CCE e do Frank ainda falta (**[aberto]**).

**Não soma semanas.** O F0 tem dois resultados que param o projeto e uma condição de escopo:

| Resultado | Quando a skill confere | O que a skill faz |
|---|---|---|
| 🚫 **Rejeitado** | **Antes** do F1, com o que as calls dizem | Para. Não dimensiona e não calcula preço. Gera o documento de rejeição com o critério, a citação (campo `f0_citacoes` do JSON) e o que precisaria mudar. Quando o motivo é sustentação ou SLA, o caminho é **vender manutenção**, não esta proposta |
| 🚩 **Parar e consultar** | Antes do F1, ou **depois do cálculo** (prazo exigido abaixo do otimista) | Dimensiona, mas o status fica 🚩, **sem preço**, e a proposta não é concluída nem vai ao cliente antes da resposta do revisor de CCE |
| **Condição de escopo** | Antes do F1 | Segue dimensionando, com a condição escrita na proposta (infra do cliente sem acesso de CCE) |

Se nenhum critério bater, segue para o F1.

---

## 0.1 Stack e tecnologia

Stack exigida pelo cliente fora da **stack padrão de CCE** → 🚫 rejeitado.

> ⏳ **[aberto] Stack padrão de CCE.** A reunião de 01/12 disse que é preciso "pegar a stack padrão" e que o Frank entrega o monorepo com a nova configuração. Até lá, a tabela abaixo é uma **lista de partida, só como placeholder**. Não afirmar ao cliente que é a stack de CCE.

| Camada | Aceito (placeholder) |
|---|---|
| Front-end web | Next.js / React |
| Mobile | Expo / React Native |
| Back-end | Node.js / TypeScript |
| Banco | Postgres, Supabase |
| Hospedagem | Ferramentas prontas de baixo custo, ou a infra do cliente (ver F5 e o item 0.3) |

| Pergunta | Onde ler | Sem resposta |
|---|---|---|
| O cliente **exige** alguma tecnologia fora da stack padrão? | Calls ("tem que ser em…", "nossa TI só aceita…") | Segue para o F1. Registrar em *Suposições* que a stack será a padrão de CCE, como premissa a validar |

Exemplos de **rejeição**: .NET, Angular, COBOL, Delphi; também Java/Spring, PHP/Laravel, Vue, Flutter, Django, Ruby on Rails (**[aberto]**: fora da lista placeholder; confirmar com o Frank).

**"Exigir" é diferente de "sugerir".** "A gente usa .NET lá, mas vocês decidem" não é exigência. Só conta se o cliente disse que **tem que ser** naquela tecnologia.

## 0.2 Offline com sincronização

Não rejeita. A escolha de banco para o offline é técnica, do monorepo de CCE, e não do cliente. Dimensionar normalmente; o peso do offline está em `F3-desenvolvimento.md`. Registrar como premissa técnica na proposta e na imersão.

## 0.3 Condições de contrato

| Pergunta | Onde ler | Resultado |
|---|---|---|
| O cliente exige **suporte 24/7, SLA ou sustentação** além da **garantia de 90 dias**? | Calls ("suporte", "manutenção", "24h") | 🚫 Rejeitado: a resposta ao gerente sugere **vender manutenção** |
| O contrato prevê **multa por atraso**? | Calls; minuta | 🚩 Parar e consultar |
| O cliente exige um prazo **menor que o cenário otimista**? | Calls (data exigida pelo **cliente**; o prazo que o gerente falou não conta) | **Conferido depois do cálculo.** 🚩 Parar e consultar, com a análise de entrega parcial (abaixo) |
| O sistema vai rodar na infra do cliente **sem acesso de CCE** para publicar e corrigir? | Calls ("nossos servidores", "a nossa TI publica") | **Condição de escopo** (abaixo). Segue o dimensionamento |

### Prazo exigido abaixo do otimista: analisar uma entrega parcial

O status continua 🚩. Antes de consultar o revisor, a skill verifica se dá para **disponibilizar antes um módulo utilizável**, num deploy parcial, enquanto o resto continua em desenvolvimento.

| Pergunta | Onde ler |
|---|---|
| Qual módulo atende à necessidade **prioritária** do cliente na data pedida? | Calls; inventário de jornadas |
| Esse módulo **funciona sozinho**, sem depender de login, cadastros, integrações ou dados que ficariam para depois? | Inventário; F2 e integrações do F3 |
| Pelo cronograma, dá para entregá-lo até a data pedida? | Somar as semanas centrais de F1, do deploy (F5), do login (F2) e das jornadas do módulo, na ordem das sprints |

- A alternativa vai para o **revisor avaliar**. Não prometer entrega antecipada ao cliente.
- **O prazo total não muda.** Não reduzir semanas nem tirar fase para caber na data.
- Se **não** houver entrega parcial viável, escrever isso na consulta.

### Infra do cliente sem acesso de CCE: condição de escopo

Não rejeita. Quando o sistema vai rodar na infra do cliente e a CCE não tem acesso:

- O **deploy é responsabilidade do cliente** e sai do escopo: o F5 fica zerado e o cronograma não tem a etapa de deploy.
- A **garantia de 90 dias não se aplica** nesse cenário, e o documento diz isso expressamente.
- Continuam com a CCE as versões parciais para o cliente revisar e a entrega do código e do pacote para o cliente publicar.

No JSON: `f0.infra_cliente_sem_acesso: true`.

## 0.4 Restrições técnicas

| Pergunta | Onde ler | Resultado |
|---|---|---|
| Algum tenant tem **código ou regra de negócio diferente** dos outros? (ver *Instâncias* no glossário) | Calls ("cada unidade tem a sua regra") | 🚩 Parar e consultar: avaliar se vale a pena. A reunião de 01/12 não recomenda multitenancy para júnior |
| Alguma integração é com sistema que, segundo o cliente, **não tem API**? | Calls (sistemas citados) | 🚩 Parar e consultar. Alternativa: importação e exportação de planilha |
| Alguma feature não tem **nenhuma** referência citada **e** não tem documentação técnica pública? | Calls | 🚩 Parar e consultar. Pode exigir prova de conceito antes da proposta |
| O produto depende de **hardware** ou sistema embarcado (Bluetooth com dispositivo próprio, IoT, leitor, impressora fiscal)? | Calls | 🚩 Parar e consultar. **[aberto]**: na reunião de 01/12 o Augusto disse que "no caso deles" isso não é problema, sem deixar claro se fala de CCE ou de outro contexto; mantido como 🚩 até confirmar |

## 0.5 Demanda pouco detalhada

Não rejeita. Falta de clareza **pode levar a vender um assessment ou discovery antes** (Pimentel, 01/12). Ver o alerta em `F1-imersao-setup.md`, item 1.2. O teto da imersão é de **4 semanas**.

---

## Formato da resposta quando o F0 para

Na rejeição, o documento `[Rejeição CCE] {projeto}.md` (gerado por `scripts/gerar_md.py`) traz: motivo, citação, outros sinais, caminhos, mensagem ao revisor e rascunho de texto ao cliente. Preencher `"f0_citacoes": {"sla_ou_sustentacao": "reunião · data · falante — \"trecho\""}` no JSON. A resposta no chat repete só o resumo abaixo e o caminho do documento.

```
🚫 Projeto rejeitado no F0 — {critério}
Motivo: {citação da call, com o minuto}
O que precisaria mudar: {ex.: cliente aceitar a stack padrão} ou "vender manutenção"
```

```
🚩 Parado no F0 — {critério}
Motivo: {citação}
Encaminhar para: revisor de CCE
Pergunta para o revisor: {pergunta objetiva}
```

Quando o critério é o prazo exigido abaixo do otimista, acrescentar:

```
Prazo exigido: {N} semanas · Faixa da skill: {otimista} / {provável} / {conservador}
Entrega parcial: {módulo, o que ele resolve, de que depende, em que sprint fica pronto pelo cronograma}
                 ou "Sem entrega parcial viável: {motivo}"
```
