# F3 — Integrações

✅ **Decisão de base:** integrações são um tópico **separado** dos fluxos. Somam no F3 **depois** do fator de formato (não são multiplicadas por ele).

**Peso fixo, sem perguntar ao gerente sobre documentação.** O gerente não tem como avaliar a API de outro sistema. A linha sai de três perguntas que as calls respondem.

---

## O teste

Para **cada** sistema externo citado nas calls (pagamento, ERP, mapa, WhatsApp, IA, planilha automática):

| # | Pergunta | Onde ler | Resultado |
|---|---|---|---|
| 0 | A troca de dados é **automática**, sem uma pessoa disparar? | Calls ("a gente sobe a planilha" × "puxa sozinho") | Se **não** (uma pessoa importa ou exporta um arquivo): não é integração, é **dependência de dados** (`F3-desenvolvimento.md`) |
| 1 | É login com Google, envio de e-mail ou upload de arquivo? | Calls | `template` (0) |
| 2 | O cliente diz que o outro sistema **não tem API**? | Calls | **F0** — parar e consultar |
| 3 | O sistema **envia e recebe**? | Calls ("só manda", "puxa de lá", "os dois") | Sim → bidirecional. Só envia ou só recebe → unidirecional |
| 4 | O outro lado é **serviço de mercado** (documentação pública **e** sandbox que a CCE acessa sozinho, sem a TI do cliente)? | Nome do serviço citado | Sim → `_doc`. Não, ou dúvida → `_sem_doc` |

**Exemplos de serviço de mercado:** Mercado Pago, Stripe, Pix via gateway, Google Maps, Mapbox, Expo Push / FCM, OpenAI / Anthropic, WhatsApp Business API, emissores de NF-e, Google Calendar, SMS.

**Caem em "sistema do cliente" (`_sem_doc`):** ERP, sistema legado, sistema sob medida e **SaaS em que o acesso depende da TI do cliente** (ex.: Totvs, Bling ou RD Station sem sandbox liberado Ã  CCE).

---

## Tabela

| Código | Linha | Mín | Central | Máx | Obrigatório na resposta |
|---|---|---|---|---|---|
| `template` | Google, e-mail, upload (S3) | 0 | 0 | 0 | |
| `uni_doc` | Unidirecional com serviço de mercado | +0,5 | +0,5 | +1 | |
| `bi_doc` | Bidirecional com serviço de mercado | +0,5 | +1 | +1,5 | |
| `uni_sem_doc` | Unidirecional com sistema do cliente | +1 | +1,5 | +2 | Cláusula + plano B |
| `bi_sem_doc` | Bidirecional com sistema do cliente ⏳ **D2** | **+4** | +4 | +5 | Cláusula + plano B |
| `sem_api` | Sistema sem API (uni ou bi) | — vai para o **F0** — | | | |

✅ **Decisão de base:** integração bidirecional com sistema do cliente (antes 1,5 / 2,5 / 3,5) **não pode custar menos de 4 semanas**, pelos riscos de depender da TI de outra empresa.

> ⏳ **D2 — em aberto:** o mínimo de `bi_sem_doc` é 4 (decidido). O central e o máximo não foram definidos. **Provisório:** 4 / 4 / 5. 🔎 Sugestão: 4 / 4,5 / 5,5.

> 🔎 **Proposta:** se o `bi_sem_doc` subiu de 2,5 para 4+ no central, o `uni_sem_doc` (1,5 no central) ficou desproporcional. Sugestão: 2 / 2,5 / 3. **Até validar:** 1 / 1,5 / 2.

---

## Funcionalidades citadas nas calls que viram integração

| Na call | Linha |
|---|---|
| Pagamento (gateway, Pix, cartão) | `bi_doc`. `bi_sem_doc` só se o pagamento passar pelo sistema próprio do cliente |
| IA (classificar, extrair, gerar, responder) | `uni_doc`. Se a IA decide sem um humano no fim: ⚠️ em *Pontos de atenção* |
| Push no app | `uni_doc` |
| WhatsApp automático | `uni_doc`; `bi_doc` se o sistema lê a resposta. Link para abrir o WhatsApp = 0 |
| E-mail | `template` |
| Aviso dentro do sistema | 0 (faz parte do módulo) |

**Não contar duas vezes:** uma integração não vira também feature atípica.

---

## Toda integração com sistema do cliente leva, na resposta

**Cláusula de contrato** (em *Pontos de atenção*):
> "A integração com {sistema} depende de o cliente fornecer acesso à API e à documentação dela até o início da sprint {n}. Sem esse acesso, a integração será substituída por importação e exportação de planilha, sem alteração de prazo."

**Plano B** (em *O que cortar*): trocar a integração por importação ou exportação manual de planilha. A economia em semanas é recalculada pelo script.

## Origem na resposta

```
Integração ERP Totvs: bidirecional com sistema do cliente (origem: reunião de apresentação do protótipo · 12/03 22:10 — "manda o pedido e recebe a nota de volta" + acesso depende da TI do cliente)
Integração Mercado Pago: bidirecional com serviço de mercado (origem: reunião de diagnóstico · 05/03 14:02 — "o cliente paga pelo Pix no app")
```
