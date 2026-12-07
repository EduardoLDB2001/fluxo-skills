# Leitura das transcrições — reunião de diagnóstico e reunião de apresentação do protótipo

A entrada padrão desta skill são as **transcrições na íntegra** das reuniões com o cliente, mais os **documentos** que o cliente mandou. **Na Fluxo não há protótipo antes do dimensionamento:** o protótipo é uma **saída** da skill (ver `prototipo.md`), não um insumo. No processo comercial de CCE, a ordem é:

1. **Reunião de diagnóstico:** 45 a 60 minutos. O cliente conta a dor, o contexto e a ideia do produto. É a reunião que sempre existe.
2. **Dimensionamento (esta skill):** sai um markdown com a faixa, as jornadas, as lacunas e a mensagem para o revisor de CCE, e a partir dele a skill de proposta e o protótipo.
3. **Reunião de apresentação do protótipo ou de proposta**, quando o gerente decide que precisa de uma segunda: o gerente apresenta o fluxograma de funcionalidades (com núcleo, extras e o que fica fora), o cliente valida, e o escopo se fecha. **[aberto]** Se essa reunião volta para a skill como insumo e re-dimensiona, ou só confirma.

A skill dimensiona **pelo que o cliente confirmou nas reuniões e nos documentos**, na ordem de prioridade do Passo 1. Não há PRD: a skill monta, a partir das falas, o inventário de jornadas, com foco no **MVP e no objetivo principal** do cliente (problem statement). Com **uma reunião só** o resultado é preliminar e tem mais lacunas e mais itens inferidos; o markdown diz o nível de inferência.

Este arquivo diz onde, nas reuniões, está cada campo do JSON do `scripts/calcular_faixa.py`. O critério completo de cada fator (pergunta, o que fazer sem resposta) está no arquivo da fase em `fatores/`; se este arquivo e `fatores/` divergirem, vale `fatores/`. **Todo campo é obrigatório:** o script não tem valor padrão e para se faltar algum.

---

## Passo 1 — O que o gerente manda

| Prioridade | Peça | Obrigatória? | Como usar |
|---|---|---|---|
| **1°** | **Transcrição da reunião de apresentação do protótipo ou de proposta**, se houver (na íntegra) | Não | Escopo validado, funcionalidades confirmadas ou descartadas, login, lojas, prazo e condições. Decide o escopo |
| **2°** | **Documentos do cliente** (planilha, norma, briefing, proposta anterior) | Não | Documento da **regra específica**. Sem ele, a regra conta do mesmo jeito, e o pedido do documento vai para *Pontos em aberto* |
| **3°** | **Transcrição da reunião de diagnóstico** (na íntegra) | Sim | Dor, público, contexto, formato ("aplicativo", "site"), offline, quem vai usar. Preenche o que os demais não cobrem |

**Sem nenhuma transcrição** (o gerente explica no chat): caminho de `insumos-e-perguntas.md`, sempre ⚠️ *Estimativa preliminar*.

### Ordem de prioridade dos insumos

Cada etapa refina a anterior: o diagnóstico traz a ideia e a reunião seguinte valida o escopo. Por isso, **o mais refinado sempre manda**: reunião de apresentação do protótipo → documento do cliente → diagnóstico. Quando dois insumos divergem, vale o de maior prioridade, e toda divergência vai para *Pontos de atenção*, dizendo qual insumo venceu. Exemplos:
- O diagnóstico fala em 3 perfis e a reunião de apresentação do protótipo confirma 2 → **2 perfis**.
- O diagnóstico traz uma tela e, na reunião de apresentação do protótipo, o cliente diz "isso não precisa" → **exclusão** (não entra na conta nem em *O que cortar*).

Como aplicar:
1. **Ler na ordem de prioridade**, começando pelo mais refinado que existir.
2. **O documento do cliente não cria escopo sozinho.** Item que só aparece num documento e que o cliente não comentou vai para roadmap *A confirmar* e, se mexe no prazo, vira lacuna.
3. **Para a linha mais leve de um fator que é decisão do cliente** (login, lojas, pagamento, multitenancy), vale a fala do cliente. Sem a fala, é lacuna.

**Só o resumo gerado pela ferramenta de notas** (Resumo, Decisões, Próximas etapas): pedir uma vez a transcrição na íntegra. O resumo é texto gerado, não fala do cliente, e não serve como citação. Se o gerente não tiver a íntegra, dimensionar pelo resumo e marcar ⚠️ *Estimativa preliminar*.

**Só o diagnóstico** (o caso comum): dimensionar normalmente, marcar ⚠️ *Estimativa preliminar, validar na segunda reunião* e dizer o que o cliente ainda precisa confirmar. `demanda_pouco_detalhada` é `true` quando o diagnóstico não fecha o que o produto faz (`fatores/F1-imersao-setup.md`, 1.2); nesse caso, avaliar **vender assessment ou discovery antes**.

---

## Passo 2 — Preparar a transcrição antes de ler

A skill aceita **dois formatos** de transcrição (e qualquer texto corrido com falas identificadas):

**Formato A — com horário.** Blocos por minuto:
```
### **00:01:25**

**{Nome}:** {fala}
```
Citação: `reunião · minuto · "trecho"`.

**Formato B — resumo e transcrição completa, sem horário.** Um documento com um **resumo gerado** (títulos como Resumo, Contexto da Reunião, Próximos Passos) e, depois, uma seção com a **transcrição completa** (em geral sob o título "Tudo"), com este cabeçalho e uma fala por linha:
```
Meeting Title: {título}
Date: {data}
Meeting participants: {nomes separados por vírgula}

Transcript:

{NOME}: {fala}
```
Citação, **sem minuto**: `reunião · data · falante — "trecho curto"`.

Para os dois:

1. **Qual reunião é qual.** Pela data do cabeçalho (ou do título): a mais antiga é a reunião de diagnóstico. Se o gerente disser outra coisa, vale o gerente.
2. **Quem é quem.** Não confiar no rótulo do falante. No formato B os rótulos podem ser genéricos (`Me`, `Them`), o nome do cliente colado ao nome de uma área (`Marketing`) ou nomes diferentes para a mesma pessoa. Cruzar com a lista de participantes e com o conteúdo: **`Me` é quem gravou** (alguém da Fluxo); quem fala da própria empresa e dos próprios processos é o cliente. Se continuar ambíguo e mexer na conta, perguntar ao gerente **uma vez**.
3. **Descartar o que não é conversa com o cliente:** conversa interna antes e depois, apresentação institucional da Fluxo, o papo social e as despedidas. Nada disso é escopo.
4. **O resumo gerado e os "Próximos passos" não são fala do cliente.** São texto da ferramenta de notas. Servem só como pista (ex.: "mandar a planilha"); a citação tem de vir da transcrição completa. No formato B, ler a seção da transcrição, não o resumo.
5. **Erros de transcrição.** A ferramenta erra termos e nomes de sistemas (ex.: "EES" no lugar de Play Store). Interpretar só quando o contexto deixa **uma leitura só** e registrar a leitura em *Suposições*. Se couber mais de uma leitura e ela mexe no prazo, é lacuna.
6. **Documento grande.** Transcrições passam de 100 mil caracteres. Ler a seção da transcrição em partes e montar o inventário por tema, sem resumir de memória; citar sempre o trecho.
7. **Reunião de discovery de processos.** Quando a reunião é de mapeamento de áreas, gargalos e ferramentas (e não de um produto de software), é provável a **demanda pouco detalhada** (F1, 1.2): avaliar assessment ou discovery antes, em vez de dimensionar um produto que ninguém descreveu.

## Passo 3 — O que conta como escopo

**Só entra na conta o que o cliente confirmou.** A transcrição tem ideias soltas, propostas do gerente e hesitações; a skill separa o que é escopo do que não é.

| O que aparece na call | Entra na conta? | Para onde vai |
|---|---|---|
| O cliente descreve uma funcionalidade como parte do produto ("a pessoa jogaria o peso… ele me daria o volume") | Sim | Inventário (Passo 4) |
| O gerente propõe e o cliente confirma **aquela** proposta ("Sim, perfeito", "é isso mesmo") | Sim | Inventário |
| O gerente propõe e o cliente não responde, muda de assunto ou responde a outra coisa | Não | Lacuna, se mexe no prazo |
| O cliente hesita ("não sei se precisa", "talvez", "seria legal ter") | Não | Lacuna, se mexe no prazo (Passo 6); senão roadmap *A confirmar* |
| O cliente descarta ("acho que não precisaria", "não precisa") | Não | Exclusão. Não pode virar corte em *O que cortar* |
| Ajuste visual (cor, nomes, ordem dos campos, textos explicativos) | Não soma | *Pontos para a imersão* |
| "Os ajustes a gente faz no decorrer do projeto" | Não soma | Ajuste dentro do escopo, não funcionalidade nova |
| "Depois a gente vê", "numa segunda versão" | Não | Roadmap *Futuro* |
| A reunião de apresentação do protótipo, o documento do cliente e a reunião de diagnóstico dizem coisas diferentes | Vale a ordem de prioridade: reunião de apresentação do protótipo → documento do cliente → reunião de diagnóstico (Passo 1) | A divergência vai para *Pontos de atenção*, com o insumo que venceu |
| **Prazo ou preço que o gerente já falou para o cliente** ("dois a três meses", "uns 30 mil") | **Nunca** | *Observações*: comparar com a faixa da skill. Se o prazo falado está abaixo do otimista, vira o ponto de atenção mais grave, porque o cliente já tem essa expectativa |
| Data ou prazo que o **cliente** exige ("precisa estar pronto até março") | Sim, no F0 | `f0.prazo_exigido_semanas` |

**A skill não acrescenta escopo.** Se achar que falta algo para o produto funcionar e ninguém falou disso nas calls, vai para *Pontos de atenção* ("as calls não cobrem X"), não para a conta.

**Toda jornada da conta tem citação do cliente.** Antes de rodar o script, conferir a coluna *Citação* do inventário linha por linha: jornada sem fala do cliente (só ideia da skill, só "seria legal", só item de documento que ninguém validou) sai da conta e vai para `jornadas_a_confirmar` no JSON e para o roadmap *A confirmar*. O script mostra, fora da faixa, quantas semanas elas somariam ("Se entrarem: +3 semanas no provável"). A regra vale sempre e pesa mais na **estimativa preliminar** (sem reunião de apresentação do protótipo): é ali que a skill tende a completar o produto com o que "todo app desse tipo tem" (revisão de 23/11/2026, Projeto I). Na resposta, a faixa sai com a conta confirmada, e a linha das jornadas a confirmar vem logo abaixo.

## Passo 4 — Montar o inventário a partir das calls

Sem PRD, a skill monta o inventário que o revisor de CCE revisa, lendo na ordem de prioridade (Passo 1): **reunião de apresentação do protótipo primeiro, depois o documento do cliente, depois a reunião de diagnóstico**. A coluna *Citação* traz a fonte de maior prioridade que sustenta a jornada. Uma linha por **jornada** (glossário, *Fluxo*):

| Jornada | Quem faz | Onde (app, web, painel) | Regra, cálculo ou documento | Integrações | Dados de fora | Citação |
|---|---|---|---|---|---|---|
| Calcular o soro | Médico | App | Fórmula da planilha da cliente, por faixa de peso e tipo de soro; aviso de concentração máxima | — | — | reunião de diagnóstico · 7:46 — "a pessoa jogaria o peso do paciente…" |

Como contar:
1. **Listar o que alguém faz do começo ao fim** no sistema, como o cliente descreveu ("o médico entra, coloca o peso e o tipo de soro, e sai com o volume e a velocidade de infusão").
2. **Fora da contagem:** login e perfis (F2), publicação nas lojas (F5 e F6) e offline (extra do F3).
3. **Juntar variações da mesma jornada.** Três tipos de soro na mesma tela de cálculo são uma jornada, não três. Escolher uma unidade (cálcio em mg ou em mEq) é um campo da jornada, não uma jornada.
4. **Jornada com muitas ações diferentes** (cadastrar, listar, editar, aprovar, exportar… mais de 8) conta 2 fluxos. Conta-se o **verbo** (glossário, *Ação*), não o controle de tela: filtros, busca, ordenar e "perto de mim" num mapa ou numa lista são uma ação só, **consultar**. Mapa com pinos, filtros e "perto de mim" é 1 fluxo (Projetos A e I).
5. **Jornada pequena e acessória é fluxo simples** (`fatores/F3-desenvolvimento.md`, 3.1, Passo 2): favoritar, lista de avisos, roteiro curado, home que só mostra o conteúdo das outras jornadas. Jornada central (listagem, agenda, catálogo, mapa, detalhe ou gestão do conteúdo principal) e histórico do usuário nunca são simples. Só com o critério inteiro atendido; na dúvida, fluxo comum.
6. **Mesma jornada do precedente conta igual.** Se o precedente (`exemplos/`) contou o mapa como 1 fluxo, o projeto novo também conta 1, salvo citação da call que mostre a diferença (ex.: o cliente pediu rota entre pontos).
7. **Registrar cada junção** em *Suposições*.

O inventário vai para o anexo da proposta (campo `criterios`, F3) e para a resposta no chat, para o revisor de CCE conferir.

## Passo 5 — Onde está cada fator

**Primeiro o F0** (`fatores/F0-viabilidade.md`). Preencher o bloco `"f0"` antes do resto:

| Campo do bloco `"f0"` | O que procurar nas calls | Como traduzir | Sem resposta |
|---|---|---|---|
| `stack_exigida_fora_da_lista` | "Tem que ser em…", "a nossa TI só aceita…" | `true` só se o cliente **exige** tecnologia fora da lista do F0. "Vocês decidem" → `false`. 🚫 rejeita | `false` + stack do template em *Suposições* |
| `sla_ou_sustentacao` | Suporte 24/7, SLA, "vocês mantêm depois" | `true` se for além da garantia de 90 dias. 🚫 rejeita | `false` + *Suposições* |
| `infra_cliente_sem_acesso` | "Fica nos nossos servidores" sem acesso de CCE | Não rejeita: o deploy fica com o cliente, o F5 zera e a proposta diz que a garantia de 90 dias não se aplica (F0, item 0.3) | `false` |
| `multa_por_atraso` | Multa, penalidade | 🚩 | `false` + *Suposições* |
| `feature_sem_referencia_nem_doc` | Feature que ninguém sabe se existe em algum lugar e não tem documentação técnica pública | 🚩 | `false`, se toda feature tem referência ou é comum |
| `hardware` | Leitor, impressora, sensor, Bluetooth com aparelho próprio | 🚩 | `false` |
| `prazo_exigido_semanas` | Data limite **exigida pelo cliente** | Comparado com o otimista **depois da conta**: abaixo dele = 🚩, com análise de entrega parcial (F0, item 0.3). Converter para semanas a partir do início previsto. "Seria para esse ano, mas não tem pressa" **não é** exigência → `null` + *Suposições* | `null` |

**Depois F1 a F6:**

| Campo do JSON | O que procurar nas calls | Como traduzir | Sem resposta |
|---|---|---|---|
| `formatos` | "Aplicativo", "baixar", "App Store", "Play Store" → app. "Site", "página na internet", "no computador" → web. "Ícone na tela, sem loja" → PWA | O cliente diz "aplicativo" para qualquer coisa: só é app nativo com loja confirmada ou recurso nativo (glossário). Cada código entra uma vez | App + `"lojas"` como lacuna |
| `fluxos_por_formato` | Onde cada jornada acontece | **Só com mais de um formato.** Mesma regra de `fatores/F3-desenvolvimento.md`, 3.2 | `compartilhado` |
| `lojas` | "Vai para a App Store e a Play Store", "disponibilizar para outros médicos", "vender" | Loja aberta ao público → teste de `fatores/F6-lojas.md` (saúde, finanças, crianças ou pagamento no app → `"sensivel"`). Só uso interno → `"nao"` | Publica + `"lojas"` em `lacunas_transcricao` |
| `niveis_acesso` | "Precisa de login?", "cada um vê os seus", tipos de pessoa que entram no sistema | Contar os tipos de pessoa que fazem login (admin conta). Teste de grandes diferenças de `fatores/F2-acesso-multitenancy.md`. "Não precisa de cadastro" confirmado → `"nenhum"` | Hesitação ("não sei se seria interessante um login") → `"1"` + `niveis_acesso` em `lacunas_transcricao` com o valor leve `"nenhum"` |
| `multitenancy` | "Várias clínicas", "cada unidade", "por filial" | Teste em ordem de `fatores/F2-acesso-multitenancy.md` | `"isolado"` + lacuna, se há mais de uma empresa; `"nao"` se só o cliente usa ou se cada usuário é independente |
| `fluxos_comuns` | Inventário (Passo 4) | Jornadas sem RN específica que não são fluxo simples | — (sem jornadas, não dimensionar) |
| `fluxos_simples` | Inventário (Passo 4) | Jornadas que atendem o critério inteiro de fluxo simples (`fatores/F3-desenvolvimento.md`, 3.1). `0` se nenhuma | Fluxo comum (linha mais pesada) |
| `jornadas_a_confirmar` (opcional) | Inventário (Passo 4), linhas sem citação do cliente | Contagem por tipo (`comuns`, `simples`, `rn_especifica`, `atipicas`). **Fica fora da conta**; o script só mostra quanto somariam | Não entra no JSON se não houver |
| `fluxos_rn_especifica` | "Tem um cálculo", "uma fórmula", "a minha planilha", "uma tabela", "segue a norma", "o primeiro que aceitar leva" | A jornada sai de `fluxos_comuns` e entra aqui quando depende de fórmula, tabela, norma ou protocolo que o cliente tem de entregar, ou tem concorrência ou imutabilidade. Conta **uma vez por jornada** | Fluxo comum, se ninguém falou de regra |
| `features_atipicas` | Tabela do Passo 7 | Só as linhas que viram feature atípica | `0` |
| `integracoes` | Outros sistemas citados: pagamento, ERP, planilha automática, mapa, WhatsApp, IA | **Peso fixo, sem perguntar ao gerente** (`fatores/F3-integracoes.md`). Tabela do Passo 7 | Funcionalidade que **pode** precisar de integração e o cliente não decidiu (ex.: "é para venda", sem dizer como cobra) → a integração mais provável na conta + `integracoes` em `lacunas_transcricao` com o valor leve (Passo 6) |
| `dependencia_dados` | "Os dados estão numa planilha", "base do governo", "sistema antigo" | `true` se registros que já existem fora precisam ser migrados, limpos ou cruzados. **A planilha que contém a fórmula ou a tabela da regra não é dependência de dados:** é o documento da RN específica | `false` |
| `offline` | "Sem internet", "no interior não pega sinal" | Só calcula ou consulta sem internet, nada sobe depois → `"local"`. Grava sem internet e sobe depois → `"sync"` | `"nao"` se ninguém falou de internet |
| `volume_alto` | "Milhares ao mesmo tempo", evento, lançamento com data | `true` só com o número ou o pico dito | `false` |
| `rn_critica` (F4) | O sistema calcula dinheiro, dose, dado clínico, prazo legal ou fiscal | `true` se **o código de CCE calcula** e o erro causa dano (`fatores/F4-testes.md`) | `true` se há cálculo de saúde, dinheiro ou legal e não se sabe quem calcula |
| `demanda_pouco_detalhada` | As duas calls inteiras | `true` se **qualquer** item de `fatores/F1-imersao-setup.md`, 1.2, for sim (falta a reunião de apresentação do protótipo; não dá para listar as jornadas do começo ao fim; formato não decidido; regra que o cliente ainda não sabe descrever) | — |
| `stack_fora_template` | Tecnologia da lista do F0 exigida e diferente do template (ex.: Supabase) | `true` só com exigência dita | `false`, ou `true` + lacuna se houve indício sem resposta |
| `deploy_infra_cliente` | "Nossos servidores", "a nossa TI publica" | `true` se dito | `false` (cliente pessoa física ou sem TI própria); lacuna se é empresa com TI e ninguém falou |
| `atipico` | "Igual ao…", "tipo o…", "as que eu já vi" (referência ao produto inteiro) | Referência citada → `false`. "Não existe nada parecido" → `true` | `true` + lacuna |

## Passo 6 — Lacunas: o que as calls não responderam

O que as duas calls não respondem vira **lacuna**:

1. **Dimensionar com o valor mais pesado plausível** (coluna *Sem resposta* do Passo 5).
2. **Mostrar quanto da venda depende das lacunas.** No JSON da régua, `"lacunas_transcricao"` lista os fatores em lacuna, e `"transcricao": true` diz que havia transcrição (a transcrição existe, mas não fala do assunto). Duas formas:
   - **Lista**, para os fatores com valor leve fixo: `["atipico", "lojas"]` (`atipico`, `stack_fora_template`, `deploy_infra_cliente`, `lojas`).
   - **Objeto**, quando o valor leve depende do projeto (`niveis_acesso`, `integracoes`): `{"niveis_acesso": "nenhum", "integracoes": ["template"], "lojas": "nao"}`. Para os quatro da lista, `null` usa o valor leve padrão.

   O script refaz a conta com o valor leve e mostra a diferença em sprints inteiras: *"Recomendado vender 12 semanas (6 sprints) = 10 + 2 que dependem de confirmar com o cliente (login e perfis, integrações), mais as semanas off."*
3. **Listar em *Lacunas para o gerente*** (chat, seção 11 e anexo da proposta): o fator, o que foi procurado nas calls e não achado, a pergunta pronta e o valor provisório.
4. **Registrar o valor provisório em *Suposições***, com `(origem: lacuna — não está nas calls)`.
5. **Status:** lacuna que mexe na faixa → ⚠️ *Precisa de revisão* até o gerente responder. Lacuna só na data de início não rebaixa o status.

**No máximo 5 perguntas por rodada**, as que mais mexem no prazo primeiro. O gerente repassa ao cliente (WhatsApp serve) e manda a resposta; a skill troca o valor, tira o fator de `lacunas_transcricao`, roda o script de novo e muda a origem para `(origem: gerente)`.

**Perguntas prontas das lacunas mais comuns:**

| Fator | Pergunta para o cliente |
|---|---|
| Login (`niveis_acesso`) | "A pessoa precisa criar conta e entrar com login, ou abre o app e já usa?" |
| Pagamento (`integracoes`) | "Como você quer cobrar: o app é pago na loja, tem assinatura dentro do app, ou é gratuito?" |
| Lojas (`lojas`) | "O app vai para a App Store e a Play Store, ou só para uso interno?" |
| Referência (`atipico`) | "Existe algum app ou site parecido que a gente possa usar de referência?" |
| Stack e infra (`stack_fora_template`, `deploy_infra_cliente`) | "Vocês exigem alguma tecnologia, ou que o sistema fique nos servidores de vocês?" |
| Documento da regra | "Você consegue mandar a planilha (ou a tabela, a norma) com as fórmulas que o sistema vai seguir?" |
| Data de início | "Qual é a data prevista de início? (para contar férias, provas e recesso)" |

**Não perguntar sobre a documentação das integrações.** O gerente não tem como responder: a skill aplica o peso fixo e registra a classificação em *Suposições*.

## Passo 7 — Funcionalidades que a régua não tem como linha

Algumas funcionalidades citadas nas calls não têm linha própria na régua. Elas **encaixam nas linhas que já existem**, sem peso novo:

| O cliente fala de… | Linha da régua | Observação |
|---|---|---|
| Pagamento (gateway, Pix, cartão, assinatura no app) | Integração `bi_doc` | Gateway e compra dentro do app são serviços de mercado. `bi_sem_doc` só se o pagamento passar pelo sistema próprio do cliente. App pago na loja (preço na Apple e no Google, sem cobrança no app) = 0 |
| IA (classificar, extrair, gerar, responder) | Integração `uni_doc` | Se a IA decide sem humano no fim, ⚠️ em *Pontos de atenção* |
| Notificação push no app | Integração `uni_doc` | |
| WhatsApp automático | Integração `uni_doc`, ou `bi_doc` se o sistema lê a resposta | Link para abrir o WhatsApp = 0 |
| E-mail | `template` | |
| Aviso dentro do sistema (ex.: "concentração acima do máximo") | 0 (faz parte da jornada) | |
| Tempo real por aviso do servidor (push) | +1 em `features_atipicas` | Atualização periódica = 0 |
| Relatório configurável pelo usuário (construtor) | +1 em `features_atipicas` | Tela fixa ou exportação PDF/Excel = 0 |
| Concorrência ("o primeiro que aceitar leva") | A jornada vira `fluxos_rn_especifica` | |
| Imutabilidade ou versionamento (prontuário que não se edita) | A jornada vira `fluxos_rn_especifica` | |
| Rotina agendada (todo dia às 8h) | A jornada vira `fluxos_rn_especifica` | Gatilho por ação do usuário = 0 |
| Upload e armazenamento de arquivos | `template` (S3) | |
| Migração ou carga de base existente | `dependencia_dados: true` | Upload simples do usuário dentro do produto = 0 |
| Relatório ou documento em template fixo | 0 (faz parte da jornada) | Não vira RN específica |
| Histórico ("ver os cálculos que eu já fiz") | Jornada a mais (fluxo comum) + login | Só se o cliente confirmou. "Não precisa de histórico" → exclusão |
| Várias empresas, unidades, clínicas | `multitenancy` (Passo 5) | |
| Sem internet | `offline` (Passo 5) | |

**Não contar duas vezes.** A mesma jornada vira RN específica uma vez só. Uma funcionalidade que já virou integração não vira também feature atípica.

## Passo 8 — Origem de cada fator

A origem cita a reunião, o minuto (formato A) ou a data e o falante (formato B), e um trecho curto da fala. Quando a fonte é um documento do cliente, cita o documento e a página ou aba. Se mais de um insumo sustenta o fator, citar o de maior prioridade (reunião de apresentação do protótipo → documento do cliente → reunião de diagnóstico):

```
# ilustrativos, para mostrar a prioridade:
Perfis: 2, médico e admin (origem: reunião de apresentação do protótipo · 21/07 4:10 — "só o médico e a gente, que cadastra") — reunião de diagnóstico falava em 3, vale a reunião de apresentação do protótipo
Jornada "acompanhar infusão": 1 fluxo comum (origem: reunião de diagnóstico · 14/07 9:20 — "trecho")
# do Projeto H:
Formato: app nativo (origem: reunião de diagnóstico · 14/07 15:04 — "tanto para a [Play Store] quanto para a App Store" / "Perfeito")
Fluxos com RN específica: 1, calcular o soro (origem: reunião de diagnóstico · 14/07 7:46 — "a pessoa jogaria o peso do paciente")
Offline: local (origem: reunião de diagnóstico · 14/07 3:02 — "tem interior que nem sinal de internet tem")
Login: lacuna (origem: lacuna — reunião de diagnóstico · 14/07 13:32, "não sei se seria interessante um login")
Prazo falado ao cliente: 2 a 3 meses (origem: reunião de apresentação do protótipo · 21/07 6:36, fala da gerente — não entra na conta)
```

## Passo 9 — Cuidados com o conteúdo das calls

- **Não copiar dado pessoal** do cliente, de paciente ou de terceiro citado na call para os exemplos do repositório. Projeto real entra nos `exemplos/` só anonimizado (Projeto A, B, C…).
- **Links de documento com acesso aberto** (Drive, Notion): não colar o link na proposta; citar só o nome do documento.
- **Valores de contrato** falados na call ficam só em *Observações* da proposta, nunca nos exemplos.
