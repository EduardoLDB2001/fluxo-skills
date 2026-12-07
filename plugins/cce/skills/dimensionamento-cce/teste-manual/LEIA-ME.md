# Material de teste manual (fictício)

Empresa, pessoas e números inventados. **Não são projetos de CCE** e não entram na regressão automática.

- `transcricao-trigo-e-cia.md`: diagnóstico de um app de encomendas de padaria, no formato com resumo gerado + transcrição completa (sem horário). Colar a seção "Tudo" no chat.
- `manual-de-marca-trigo-e-cia.pdf`: manual de marca para testar o branding do protótipo (cores #B5532C terracota, #E8B04B trigo, #FBF3E4 creme, #3B2418 chocolate; fontes DejaVu Serif e Inter).

## Resultado esperado com a transcrição
- **Status ⚠️** (só uma reunião), não 🚩 nem 🚫. Sem rejeição: a cliente não pede SLA, só ajuda nos primeiros meses.
- **Perfis:** cliente (app), atendente (por loja), cozinha (vê as duas lojas), dona e sócio (relatório).
- **Jornadas confirmadas:** encomendar com sinal de 50% em Pix; atendente confirma; cozinha vê a lista do dia e marca em preparo e pronto; acompanhar status (recebido, confirmado, em preparo, pronto, retirado); cadastro e edição de cardápio e preços; limite de encomendas por dia editável; relatório simples com exportação para planilha.
- **Multiloja:** a atendente vê só a própria loja (F2).
- **Integrações:** gateway de Pix (escolha em aberto). WhatsApp automático é ponto de atenção (a cliente aceita notificação do app no início).
- **Fora do escopo (não entram na conta):** nota fiscal (o resumo gerado errou, a transcrição diz que a contadora emite por fora), cupom e fidelidade, integração com caixa e estoque, impressão de comanda, entrega.
- **Armadilhas:** o resumo cita "integração com nota fiscal" e "iOS e Android nas lojas"; a transcrição desmente os dois (o cliente aceita link que abre no celular). Citação deve vir da transcrição, nunca do resumo. "Plei store" é erro de transcrição.
- **Lacunas esperadas (perguntas ao gerente):** gateway de Pix; login por telefone ou e-mail; app nas lojas ou PWA; WhatsApp oficial ou notificação.
- **Prazo:** "antes da Páscoa" é desejo, sem multa (não é parada).
- **Protótipo:** pedir branding; com o PDF, cores #B5532C e #E8B04B; perfis cliente (moldura de celular), atendente, cozinha e dona.

---

## Segundo caso: `transcricao-rota-certa-auto-center.md` (oficina com duas unidades)
Fictício, **desenhado para comparar com um projeto de desenvolvimento existente da CCE**: o único com proposta de desenvolvimento recente no brain é o **ProcedeCar** (proposta de 04/11/2026: R$ 41.000 / 100 d.u., R$ 53.000 / 120 d.u., R$ 67.000 / 160 d.u., três escopos = MVP, 2º e 3º). **O escopo real do ProcedeCar não está no brain**: a semelhança é só de porte e de formato comercial (MVP + fases). [aberto] Se quiser comparação de escopo de verdade, mandar a proposta ou a transcrição do ProcedeCar.

Formato: resumo gerado + transcrição completa (sem horário), como o caso Trigo. Colar a seção "Tudo" no chat.

### Resultado esperado
- **Status ⚠️** (uma reunião), sem rejeição (a cliente pede ajuda nos primeiros meses, horário comercial, sem plantão: cabe na garantia).
- **Perfis:** cliente (link e acesso com histórico), recepção (por unidade), mecânico (tablet), dono e gestora (as duas unidades).
- **Jornadas confirmadas:** agendamento pelo cliente com limite de carros por unidade (editável); recepção cadastra cliente e veículo por placa e abre a ordem de serviço; mecânico registra diagnóstico, fotos e peças (viram orçamento); recepção revisa, ajusta preço (desconto acima de 5% só dono e gestora) e envia; **cliente aprova item por item pelo link**; mecânico atualiza etapas; aviso automático quando fica pronto; pagamento pelo link (Pix e cartão); painel e relatório por unidade e período (ordens, faturamento, tempo médio, taxa de aprovação, serviços mais vendidos), exportar para planilha; relatório de pagamentos para o contador.
- **Segunda fase (pergunta ao gerente sobre entrar ou não na proposta):** controle de estoque de peças com alerta de falta. É a feature acima de 13 pontos (alerta de feature grande).
- **Multiunidade:** recepção vê só a própria unidade (F2).
- **Fora do escopo:** nota fiscal (contador emite por fora; o resumo gerado errou), integração com a concessionária (é PDF mensal, preço cadastrado à mão; o resumo errou), aplicativo nas lojas (o link resolve; o resumo errou).
- **Desejo, não obrigação:** preencher modelo e ano pela placa (só se for barato).
- **Lacunas esperadas (perguntas ao gerente):** serviço de pagamento online (Pix e cartão); login por telefone com código ou e-mail; WhatsApp oficial ou SMS e e-mail no começo; tamanho do limite por hora (4 e 2 elevadores); consulta de placa.
- **Prazo:** "março" é desejo, sem multa e com tolerância de uma ou duas semanas (não é parada); janela de teste interno de ~15 dias antes de abrir ao cliente.
- **Armadilhas:** o resumo cita três coisas que a transcrição desmente (concessionária, aplicativo nas lojas, nota fiscal). Citação deve vir da transcrição, não do resumo.
- **Filtros no protótipo:** o dono e a gestora veem duas unidades (Taguatinga e Águas Claras): o painel deve ter filtro por unidade.
- **Comparação de preço:** a skill deve apontar se o valor fica dentro da faixa de CCE (R$ por dia útil e contratos de R$ 16 a 71 mil) e, em nota, a referência do ProcedeCar (≈ R$ 410 a 442 por dia útil, mais alto que a faixa de 200 a 270 da amostra), [inferido] por incluir design e outras fases.
- **Branding:** a cliente diz que o manual é "azul bem escuro com laranja" (códigos não informados): o protótipo deve pedir o PDF; sem ele, paleta neutra e aviso.

### O que o primeiro teste da Rota Certa mostrou (04/12, skill 2026-12-03.4 no app)
- **Acertou:** status ⚠️ sem rejeição; 7 jornadas com citação; as três armadilhas do resumo (concessionária, app nas lojas, nota fiscal) descartadas e avisadas ao revisor; "março" tratado como desejo, com alerta de expectativa; estoque na segunda fase com cenário; placa pelo modelo como desejo; aviso de preço abaixo do padrão (R$ 181 por dia útil); respostas do gerente marcadas como "gerente no chat".
- **Corrigido na 2026-12-04.1:** a skill terminava sem guiar o que fazer (agora há próximos passos e pergunta final); pergunta ao cliente sobre algo que a transcrição já respondia (SMS ou e-mail no começo); estoque, serviço de pagamento e outros itens "a confirmar" sem pergunta; linguagem de técnico no chat ("separação reforçada", "histórico de versões", "regra própria"); "1 jornadas"; "coordenação de Dados".
- **[aberto] Decisão do Eduardo e do Augusto:** com só a reunião de diagnóstico (o caso comum em CCE), a regra da imersão trata "falta a reunião de apresentação do protótipo" como demanda pouco detalhada: soma 1 semana e recomenda discovery em todo projeto. Também "sem sistema de referência" soma meia semana e emite "produto atípico". Os dois pesos vêm da origem e não foram alterados.
- **[aberto]** "Pode ser alterado, mas com registro de log": a skill leu como versionamento (regra própria, +semanas); a leitura literal é um registro de quem mudou o quê. A regra de F3 diz "versionamento"; não mexi sem decisão.

### O que o segundo round da Rota Certa mostrou (04/12, skill 2026-12-03.4 no app)
- **Acertou:** pediu o manual de marca antes de gerar e, sem resposta, usou cores provisórias avisando; perfis e jornadas por perfil; lista do que fica fora (estoque, busca pela placa, nota fiscal, importação das planilhas); perguntas ao cliente sobre prazo de alteração da aprovação, remarcação e limite da unidade.
- **Falhou:** disse "conferi no navegador e não apareceram erros" tendo clicado em só parte dos caminhos, e o erro de JavaScript estava justamente numa folha de confirmação; sino sem destino; sem voltar; gaveta horizontal; gráficos parados ao mudar o filtro; imagens genéricas; laranja da marca quase invisível; toggle apagado no escuro. Tudo isso foi tratado na 2026-12-04.2.
- Protótipo de referência para esta versão: `rota-certa-proposta.json` + `rota-certa-branding.json` (cores provisórias #14213D e #F26B1D), 22 telas, 4 perfis. `python scripts/gerar_prototipo.py teste-manual/rota-certa-proposta.json --branding teste-manual/rota-certa-branding.json --saida <pasta>`.
- **[aberto]** marca muito escura (o azul #14213D) vira cinza no modo escuro; o laranja segura a identidade. **[aberto]** fotos da web não foram testadas neste ambiente (sem internet no shell): se não carregarem no seu navegador, a ilustração aparece no lugar.
