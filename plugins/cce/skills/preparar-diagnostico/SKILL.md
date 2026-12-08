---
name: preparar-diagnostico
description: Prepara o gerente comercial de CCE (Fluxo) para a reunião de Diagnóstico com um lead — pesquisa pública da empresa, hipóteses de gargalo, cases semelhantes, benchmarks, perguntas e roteiro da conversa. Use quando disserem "vou fazer um diagnóstico com X", "me prepare para a reunião com a empresa Y" ou colarem o nome, site ou ramo de um lead antes da primeira reunião.
---

# Preparar o Diagnóstico (CCE · Fluxo)

**Versão desta skill: `2026-12-08.1`** (v0). Roda **antes** do Diagnóstico. Depois da reunião, a transcrição vai para `dimensionamento-cce`; a revisão de como a reunião foi conduzida é a skill `revisar-diagnostico` (só para o usuário).

Entrega **um markdown** `[Pré-diagnóstico] {empresa}.md` (ver `contrato-md.md` da skill de dimensionamento para o padrão de nomes). Linguagem de CCE e Fluxo: ver `terminologia.md` da skill de dimensionamento.

## Regra de ouro

Pesquisa pública gera **hipótese**, nunca fato sobre o cliente. Tudo que vem da internet é marcado `[público]` com link e data; o que a skill deduz é `[hipótese]`; o que só o cliente pode dizer vira **pergunta**. Número de benchmark só entra com fonte; sem fonte, não entra. Nunca inventar case, cliente ou resultado.

## Procedimento

1. **Entrada.** A entrada do processo é o **card do Pipefy com o pré-diagnóstico** (se existir, ler primeiro); pedir só o que falta: nome da empresa, site ou redes, ramo, quem é o contato (cargo e trajetória) e como o lead chegou. A preparação cabe em cerca de 10 minutos de leitura pelo gerente. Com isso, já dá para começar; não bloquear por falta de detalhe.
2. **Pesquisa pública** (WebSearch e WebFetch; no máximo 8 buscas): o que a empresa vende e para quem, tamanho aparente (equipe, unidades, volume), canais de atendimento e venda, ferramentas visíveis (site, app, formulário, WhatsApp, marketplace), notícias e vagas abertas (vaga de operação indica gargalo). Registrar cada achado com link.
3. **Hipóteses de gargalo** (2 ou 3, como no playbook comercial), cada uma no formato: *sintoma observável → possível causa → como confirmar na conversa*. Ordenar pela chance de ser a dor principal. Marcar `[hipótese]`.
4. **Cases e referências.** Separar **um case da própria Fluxo** do mesmo tipo de projeto (inovação ou gestão interna) para usar no pitch e na proposta de valor; se a biblioteca de cases não estiver acessível, dizer que não foi consultada e nunca inventar. Depois, casos públicos de empresas parecidas, com fonte. Se a biblioteca de cases da Fluxo existir e estiver acessível, ela vem antes da internet; hoje isso é **[aberto]**: dizer que não foi consultada.
5. **Benchmarks.** Só os que ajudam a dimensionar o impacto na conversa (ex.: tempo gasto em tarefa manual, taxa de no-show do ramo). Cada um com fonte, ano e ressalva de comparabilidade. Em dúvida, deixar de fora.
6. **Perguntas do Diagnóstico**, na ordem da ficha de qualificação de `dimensionamento-cce`: (a) problema, (b) impacto em números, (c) prioridade e evento crítico, (d) decisores, (e) orçamento. Para cada critério: pergunta de abertura, pergunta de aprofundamento e o que conta como resposta clara. Incluir também os insumos do dimensionamento (perfis de acesso, jornadas, integrações, prazo crítico, dados existentes). Perguntas em linguagem de conversa, uma por vez.
7. **Roteiro da reunião** (40 a 45 min; é um mapa, não um script: conversa, não questionário). Seguir a cola de bolso do playbook comercial: abertura (0 a 5 min apresentação, participantes e **aviso de gravação com concordância explícita**; 5 a 7 pitch da Fluxo em até 2 min; 7 a 11 contexto da empresa); diagnóstico (11 a 21 cenário e desafio, do início ao fim, antes de falar de telas; 21 a 25 indicadores; 25 a 30 impactos, com número nem que seja estimado; 30 a 33 prioridade e evento crítico; 33 a 39 requisitos: regras, perfis e sistemas); fechamento (39 a 41 proposta de valor com case; 41 a 43 decisão e investimento; 43 a 45 avanço: recapitular, marcar o Aprofundamento, convidar decisores e criar o grupo). Mapear quem são os participantes e o papel de cada um. Saída obrigatória: gravação e transcrição salvas, scorecard de qualificação preenchido, data do Aprofundamento marcada, decisores convidados e registro no Pipefy.
8. **O que não prometer.** Sem preço fechado, prazo ou escopo na reunião de Diagnóstico: o playbook permite citar só uma **faixa de investimento** de projetos semelhantes, e a faixa vem da coordenação (não digitar valor da skill; `R$ XX e YY` fica como lacuna a preencher). O prazo vem da skill de dimensionamento.
9. **Validar** com `python3 -I scripts/validar_pre.py <arquivo.md>` e responder no chat: resumo de 3 linhas, as 3 hipóteses principais, a pergunta mais importante, e o que não foi possível acessar.

## Formato do markdown

Títulos fixos, nesta ordem: `# Pré-diagnóstico — {empresa}`, `## Resumo`, `## O que é público sobre a empresa`, `## Hipóteses de gargalo`, `## Cases e referências`, `## Benchmarks`, `## Perguntas do Diagnóstico`, `## Roteiro da reunião`, `## O que não foi possível acessar`. Rodapé: `<!-- pre-diagnostico: v1 -->`. Cada linha da seção pública termina com `[público] (fonte: URL, data)`.

## O que depende de decisão da equipe

- **[aberto]** Biblioteca de cases e de SDR da Fluxo (onde fica, quem mantém).
- **[aberto]** Se o gerente comercial já recebe o lead com alguma ficha de pré-qualificação; se sim, ela entra na etapa 1.
- **[aberto]** Se esta etapa é oficial no processo de CCE; hoje é prática sugerida, a validar com Augusto. O playbook comercial já prevê 10 minutos de preparação antes de todo Diagnóstico.
