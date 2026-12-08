---
name: revisar-diagnostico
description: Revisa como o gerente comercial de CCE (Fluxo) conduziu a reunião de Diagnóstico ou de Aprofundamento, a partir da transcrição — o que ficou claro, o que faltou perguntar, o que apertar na próxima. Uso privado do usuário. Use quando pedirem "revisa minha reunião", "como fui no diagnóstico", "revisão do aprofundamento" ou colarem uma transcrição para avaliar a condução.
---

# Revisar a reunião (CCE · Fluxo)

**Versão desta skill: `2026-12-08.1`** (v0). **Uso privado**: o resultado é para o próprio gerente que conduziu a reunião. Não gerar versão para a diretoria, para o revisor de CCE nem para o cliente, e não comparar pessoas. Isso muda só se o usuário decidir (**[aberto]**).

Não é a revisão do dimensionamento (essa é do revisor de CCE) nem é um julgamento de pessoa: é um espelho da conversa, com evidência na transcrição e uma ação concreta para a próxima.

## Dois modos

- **Diagnóstico** (padrão): a primeira reunião com o lead.
- **Aprofundamento**: a reunião em que o protótipo é mostrado tela a tela. Mesmo procedimento, com a grade extra do fim deste arquivo.

## Procedimento

1. **Receber** a transcrição (ou notas). Se vier só resumo, avisar que a revisão fica limitada ao que o resumo mostra.
2. **Sinais objetivos:** `python3 -I scripts/sinais.py <transcricao.md> --fluxo "Nome1,Nome2,Me" --modo diagnostico|prototipo` (`--json` para ler programaticamente). Os limiares são **provisórios**; tratar como pista, nunca como nota.
3. **Leitura qualitativa**, com a grade abaixo. Cada ponto traz o trecho da transcrição (curto, com quem falou). Sem trecho, não afirmar.
4. **Responder** neste formato, curto e em prosa quando possível:
   - **O que funcionou** (2 a 3 pontos com trecho).
   - **O que ficou em aberto** na ficha de qualificação: problema, impacto em números, prioridade e evento crítico, decisores, orçamento (claro / parcial / não discutido), na ordem em que a reunião deveria ter coberto.
   - **O que apertar na próxima** (no máximo 3 ações, cada uma com uma frase pronta para dizer).
   - **Para o dimensionamento:** se a transcrição dá base para dimensionar ou se vale uma reunião extra (usar `dimensionamento-cce`; o semáforo de qualificação e a decisão de avanço vivem lá).
   - **O que não foi possível acessar.**
5. **Registrar** só se o usuário pedir. Não guardar a revisão em lugar compartilhado.

## Grade do Diagnóstico (própria da Fluxo)

1. **Abertura:** apresentação, **mapeamento de quem está na reunião e do papel de cada um**, agenda e duração combinadas (40 a 45 min), **aviso de gravação com concordância explícita**, e o objetivo dito com clareza (entender se há um problema que faça sentido resolver juntos, não vender).
2. **Escuta (conversa, não questionário):** o cliente fala mais que a Fluxo; perguntas abertas antes de fechadas; uma pergunta por vez; aprofundar a dor relevante antes de mudar de tema; sem sugerir solução nem falar de telas antes de entender o processo do início ao fim. **Pitch da Fluxo em até 2 minutos**, ligado ao contexto do lead e devolvendo a palavra.
3. **Problema real:** a dor aparece como situação concreta (um caso, uma rotina), não como pedido de funcionalidade.
4. **Impacto em números:** o cliente quantificou (tempo, dinheiro, volume) e a origem do número está clara.
5. **Prioridade e evento crítico:** há uma data ou motivo para agir agora.
6. **Decisores:** quem decide, quem influencia, quem usa; quem não estava na sala.
7. **Orçamento:** existe verba, faixa ou processo para aprovar. Citar só uma **faixa** de projetos semelhantes é permitido pelo playbook; preço fechado, não.
8. **Recapitulação com as palavras do cliente:** antes de fechar, devolver o que foi entendido e pedir confirmação.
9. **Próximos passos e saída obrigatória:** Aprofundamento com data marcada, decisores convidados, scorecard de qualificação preenchido (verde, amarelo, vermelho por critério) e registro no Pipefy, com responsável e data.
10. **Postura:** sem preço fechado, prazo ou escopo prometidos; sem desqualificar a ferramenta atual do cliente; case da Fluxo usado com número que tem fonte.

## Grade extra: Aprofundamento

1. **Contextualização:** lembrar o problema e as palavras do cliente que o protótipo responde, antes de abrir as telas.
2. **Fluxo tela a tela:** cada jornada mostrada na ordem de uso, com pausa para o cliente reagir.
3. **Reações registradas:** o que o cliente corrigiu, acrescentou ou cortou, com a fala.
4. **Requisitos técnicos novos** (integrações, perfis, dados) que surgiram; o que ficou como suposição.
5. **Validação explícita:** o cliente confirmou que o protótipo representa o que ele precisa?
6. **Itens em aberto do checklist técnico** tratados (integrações, perfis, dados, hospedagem, app); o que não foi respondido virou premissa por escrito.
7. **Escopo V1 e V2** conversado e **rota (A, B ou C)** discutida com o coordenador; a faixa alinhada, sem negociar preço.
8. **Saída:** requisitos validados e registrados, proposta agendada em 2 a 3 dias com os decisores, e a pergunta "quem mais deveria ver o protótipo antes da proposta?" feita.
9. **Depois da reunião:** pedir a nova transcrição ou as notas e atualizar o dimensionamento (`dimensionamento-cce`, prévia de atualização pós-protótipo).

## Limites

- Linguagem de CCE e Fluxo (`terminologia.md` da skill `dimensionamento-cce`). Nada de termos de outras empresas ou metodologias.
- Os limiares do script e a grade são **provisórios, a validar** com o usuário e com Augusto.
- A revisão da reunião de proposta é um item futuro e não faz parte desta versão.
