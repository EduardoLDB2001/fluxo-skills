---
name: preparar-diagnostico
description: Prepara o gerente comercial de CCE (Fluxo) para a reunião de Diagnóstico com um lead — pesquisa pública da empresa, hipóteses de gargalo, cases semelhantes, benchmarks, perguntas e roteiro da conversa. Use quando disserem "vou fazer um diagnóstico com X", "me prepare para a reunião com a empresa Y" ou colarem o nome, site ou ramo de um lead antes da primeira reunião.
---

# Preparar o Diagnóstico (CCE · Fluxo)

**Versão desta skill: `2026-12-07.1`** (v0). Roda **antes** do Diagnóstico. Depois da reunião, a transcrição vai para `dimensionamento-cce`; a revisão de como a reunião foi conduzida é a skill `revisar-diagnostico` (só para o usuário).

Entrega **um markdown** `[Pré-diagnóstico] {empresa}.md` (ver `contrato-md.md` da skill de dimensionamento para o padrão de nomes). Linguagem de CCE e Fluxo: ver `terminologia.md` da skill de dimensionamento.

## Regra de ouro

Pesquisa pública gera **hipótese**, nunca fato sobre o cliente. Tudo que vem da internet é marcado `[público]` com link e data; o que a skill deduz é `[hipótese]`; o que só o cliente pode dizer vira **pergunta**. Número de benchmark só entra com fonte; sem fonte, não entra. Nunca inventar case, cliente ou resultado.

## Procedimento

1. **Entrada.** Pedir só o que falta: nome da empresa, site ou redes, ramo, quem é o contato e como o lead chegou. Com isso, já dá para começar; não bloquear por falta de detalhe.
2. **Pesquisa pública** (WebSearch e WebFetch; no máximo 8 buscas): o que a empresa vende e para quem, tamanho aparente (equipe, unidades, volume), canais de atendimento e venda, ferramentas visíveis (site, app, formulário, WhatsApp, marketplace), notícias e vagas abertas (vaga de operação indica gargalo). Registrar cada achado com link.
3. **Hipóteses de gargalo** (3 a 5), cada uma no formato: *sintoma observável → possível causa → como confirmar na conversa*. Ordenar pela chance de ser a dor principal. Marcar `[hipótese]`.
4. **Cases e referências.** Procurar casos públicos de empresas parecidas que resolveram algo parecido (ramo, porte, tipo de sistema). Citar fonte. Se a biblioteca de cases da Fluxo existir e estiver acessível, ela vem antes da internet; hoje isso é **[aberto]**: dizer que não foi consultada.
5. **Benchmarks.** Só os que ajudam a dimensionar o impacto na conversa (ex.: tempo gasto em tarefa manual, taxa de no-show do ramo). Cada um com fonte, ano e ressalva de comparabilidade. Em dúvida, deixar de fora.
6. **Perguntas do Diagnóstico**, na ordem da ficha de qualificação de `dimensionamento-cce`: (a) problema, (b) impacto em números, (c) prioridade e evento crítico, (d) decisores, (e) orçamento. Para cada critério: pergunta de abertura, pergunta de aprofundamento e o que conta como resposta clara. Incluir também os insumos do dimensionamento (perfis de acesso, jornadas, integrações, prazo crítico, dados existentes). Perguntas em linguagem de conversa, uma por vez.
7. **Roteiro da reunião** (tempos como sugestão): abertura e contexto do lead; problema e rotina atual; impacto; prioridade; quem decide e como decidem; orçamento e prazo; próximos passos e combinado de retorno. Fechar sempre com a recapitulação nas palavras do cliente.
8. **O que não prometer.** Sem preço, prazo ou escopo na reunião de Diagnóstico; o prazo vem da skill de dimensionamento. Se o lead insistir, usar a faixa só depois do revisor.
9. **Validar** com `python3 -I scripts/validar_pre.py <arquivo.md>` e responder no chat: resumo de 3 linhas, as 3 hipóteses principais, a pergunta mais importante, e o que não foi possível acessar.

## Formato do markdown

Títulos fixos, nesta ordem: `# Pré-diagnóstico — {empresa}`, `## Resumo`, `## O que é público sobre a empresa`, `## Hipóteses de gargalo`, `## Cases e referências`, `## Benchmarks`, `## Perguntas do Diagnóstico`, `## Roteiro da reunião`, `## O que não foi possível acessar`. Rodapé: `<!-- pre-diagnostico: v1 -->`. Cada linha da seção pública termina com `[público] (fonte: URL, data)`.

## O que depende de decisão da equipe

- **[aberto]** Biblioteca de cases e de SDR da Fluxo (onde fica, quem mantém).
- **[aberto]** Se o gerente comercial já recebe o lead com alguma ficha de pré-qualificação; se sim, ela entra na etapa 1.
- **[aberto]** Se esta etapa é oficial no processo de CCE; hoje é prática sugerida, a validar com Augusto.
