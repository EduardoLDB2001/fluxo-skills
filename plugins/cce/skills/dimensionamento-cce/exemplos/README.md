> **Casos de referência**, anonimizados: servem de comparação em semanas e de teste de regressão (`scripts/testar_exemplos.py`). **Não são projetos de CCE.**

# Exemplos — base de casos de referência de CCE

Cada projeto tem uma ficha `.md`: o que era, como a régua classificou, comparação com o realizado e, no fim, a seção **Entrada da régua** com o JSON que o script lê (para rodar de novo quando a régua mudar). Os scripts aceitam o `.md` direto: usam o primeiro bloco ```json do arquivo.

| Projeto | Formato | Perfis | Fluxos (comuns + simples + RN) | Faixa da régua (otim. / prov. / cons.) | Vendido | Situação |
|---|---|---|---|---|---|---|
| [Projeto A](projeto-a.md) | PWA | 3, poucas diferenças | 4 + 0 + 0 | 9 / 12 / 16 | 12 | No prazo |
| [Projeto B](projeto-b.md) | App nativo, offline | nenhum | 1 + 0 + 1 | 10 / 13 / 20 | 12 | Em execução |
| [Projeto C](projeto-c.md) | Web + app | 5, grandes diferenças | 3 + 0 + 1 | 13 / 18 / 24 | 11 | Atrasou (~14) |
| [Projeto D](projeto-d.md) | App + painel web | 2–3, poucas diferenças | 5 + 0 + 0 | 13 / 18 / 23 | 18 | Em execução, sem atraso |
| [Projeto I](projeto-i.md) | PWA | 3, poucas diferenças | 5 + 4 + 0 | 11 / 15 / 20 | ~14 (estimado) | Em execução. Mesmo tipo de produto do Projeto A. Base da revisão de 23/11/2026 (fluxo simples); realizado ainda não medido |
| [Projetos E e F](projetos-e-f-pendente.md) | ? | ? | ? | não calibrado | 34 / 38 | Em execução |
| [Projeto H](projeto-h.md) | App nativo, offline | 1 (login em aberto) | 0 + 0 + 1 | 10 / 13 / 20 | — | Em negociação. **Primeiro dimensionado pelas transcrições** do diagnóstico e da apresentação do protótipo: exemplo completo de `leitura-transcricoes.md`, com a proposta em [projeto-h-proposta.md](projeto-h-proposta.md) |
| [Projeto H proposta](projeto-h-proposta.md) | App nativo, offline | 1 (login em aberto) | 0 + 0 + 1 | 10 / 13 / 20 | — | JSON da Proposta Técnica do Projeto H (`scripts/gerar_proposta.py`) |
| [PetAgenda (fictício)](ficticio-petagenda.md) | App + painel web | 4 | 4 + 0 + 0 | 14 / 18 / 24 | — | Resposta completa de exemplo (sem transcrição) |
| [PetAgenda proposta (fictício)](ficticio-petagenda-proposta.md) | App + painel web | 4 | 3 + 0 + 1 | 14 / 19 / 26 | — | JSON modelo da Proposta Técnica (`scripts/gerar_proposta.py`) |

**`fluxos_por_formato` (desde 22/10/2026):** com mais de um formato, o JSON diz em que código cada fluxo existe. Nos Projetos C e D, todos os fluxos estão como `compartilhado` (mesmo resultado de antes), porque as fichas não dizem onde cada jornada vive. É um palpite a conferir no hand-off: se as jornadas forem de um código só, a régua do C cai (o que aproxima do realizado) e a do D pode ficar abaixo do vendido. A proposta modelo da PetAgenda já distribui os fluxos por código.

Os Projetos A a D são **anteriores à leitura das calls**: os fluxos foram contados a partir das tasks do Notion. O Projeto H é o primeiro dimensionado pelas transcrições (fluxo = jornada descrita pelo cliente); quando ele terminar, vira o primeiro precedente para conferir essa leitura.

**Fluxo simples (desde 23/11/2026, D6 provisório):** jornada pequena que a leitura das calls separa (favoritos, roteiros, avisos) pesa 0,25 / 0,5 / 0,75. Os Projetos A a D e o H ficaram com `fluxos_simples: 0`, porque a contagem deles já juntava essas partes nas jornadas grandes; os números não mudaram.

**Números da régua atual (22/10/2026):** as faixas da tabela e das fichas saem do script de hoje, sem o fator Claude Code (removido em 20/10/2026) e sem o fator de cliente com pouca disponibilidade. Quando a régua mudar, rodar `python ../scripts/testar_exemplos.py`: ele roda a régua em cada ficha e mostra quais linhas desta tabela ficaram desatualizadas.

## Como achar um precedente

1. Mesmo **tipo de produto** e mesmo **formato** primeiro (ex.: guia com mapa em PWA → Projetos A e I).
2. Depois o número de **fluxos** e o tipo de **níveis de acesso**.
3. Se nenhum bate, escrever "sem precedente comparável". Não forçar.

## Como comparar com o precedente
- **Em semanas, nunca em reais.** A regra de preço mudou em 23/10/2026; um projeto vendido antes vale outro preço hoje.
- **Fator por fator, numa tabela** (fator | precedente | projeto novo | por quê). A mesma jornada conta igual nos dois (mesmo tipo, mesmo número de fluxos), e o mesmo conjunto de perfis cai na mesma linha do F2, salvo citação da call que mostre a diferença.
- **O precedente é um dado, não um veredito.** Projeto vendido ou terminado nunca "estava escopado errado" na resposta da skill. Se a régua ficar mais de 30% longe dele, a primeira suspeita é a contagem do projeto novo; o que sobrar vai para a área de projetos como ⚠️, com as linhas que divergem.

## Como adicionar um projeto novo

Quando um projeto terminar:
1. Criar `nome.md` no mesmo formato dos outros, com **vendido × realizado** e a causa dos desvios (puxar da retrospectiva).
2. No fim dele, a seção **Entrada da régua** com o JSON dos fatores, como a área de projetos classificaria hoje.
3. Rodar `python ../scripts/calcular_faixa.py nome.md`.
4. Atualizar a tabela acima e a tabela de Calibração em `regua-dimensionamento.md`, e rodar `python ../scripts/testar_exemplos.py` para conferir que a linha nova bate.
5. Se 2 ou mais projetos errarem para o mesmo lado no mesmo fator, ajustar o peso no script **e** na régua, e registrar no "Registro das fontes".

Não copiar valores de contrato nem dados pessoais de clientes para estas fichas.
