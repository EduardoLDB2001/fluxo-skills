# Criatividade: como o deck deixa de parecer IA

Aprendido com a avaliação do usuário. Visuais testados em dois decks: `exemplos/diagnostico/` (árvore de perdas, linha demanda × capacidade, decomposição de OEE, Pareto, mapa de calor, diagrama de espaguete, mapa de fluxo de valor, tabela de iniciativas com barras, arco de ondas) e exemplos antigos de viabilidade (não incluídos) (mapa, citação, régua de preço, corte técnico, cascata, curva de caixa, matriz de risco, Gantt). A primeira versão do teste "Cubo Claro" foi reprovada por parecer feita por IA; a segunda (`exemplos/viabilidade/`) é a versão revisada. O que mudou entre as duas virou regra.

## O que denunciava IA na versão reprovada
- Todo slide seguia a mesma fórmula: título + subtítulo + linha + bloco de conteúdo.
- Os mesmos arcos laterais em todos os slides escuros.
- Três números grandes lado a lado repetidos em vários slides.
- Cards de cenário idênticos, tabelas genéricas, agenda escrita como linha de texto.
- Números redondos demais (R$ 2.300, 286, 41%) e curvas desenhadas em linha reta.

## Regra principal: cada slide de conteúdo tem um visual próprio, feito para aquele dado
Antes de desenhar, pergunte: "qual é a forma visual natural deste dado?" e desenhe essa forma em SVG, com rótulos em `<p>` fixos por cima.

| Tipo de informação | Visual que um consultor desenharia |
|---|---|
| Distribuição geográfica | Mapa esquemático com bolhas proporcionais (raio ∝ √valor), raio de cobertura tracejado, nota "Mapa esquemático, fora de escala" |
| Voz do cliente | Citação grande com aspas laranja, atribuição curta e asterisco para a fonte |
| Comparação de preço ou posicionamento | Régua de preço com pontos, hastes e rótulos alternando de altura, faixa destacada para o espaço vazio |
| Processo técnico / engenharia | Diagrama em corte ou isométrico do objeto real (bloco, peça, máquina) com setas e linhas de chamada |
| Dor com custo (conta aberta) | A conta como equação em blocos (volume × frequência × valor = custo), cada bloco com a sua premissa |
| Risco ou impacto sem número | Cadeia "se nada mudar": três degraus de consequência, do mais próximo ao mais caro |
| Fases do projeto | Chevrons numerados, uma cor por fase, com "o cliente recebe" abaixo de cada um |
| Cronograma | Gantt por semana com losangos nos marcos e a linha de reuniões de cada fase |
| Retorno de 60 dias | Linha do tempo (linha de base, entrega, 60 dias depois) sobre painel escuro com indicador e meta |
| Entregáveis e critério de aceite | Tabela por fase com cabeçalho escuro e linhas alternadas, no máximo seis linhas |
| Opções de investimento | Três cards lado a lado, cabeçalho escuro; a recomendada em laranja pleno |
| Fora do escopo e premissas | Dois cards em colunas, o das premissas com borda laranja |
| Ferramentas da trilha | Lista numerada com número grande em laranja, uma linha por ferramenta |
| Case por semelhança | Quatro cards em sequência (cliente, problema, o que foi feito, o que mudou), o último em destaque |
| Gancho do "Por que agora" | Faixa laranja de lado a lado com o gancho em branco |
| Decisão e próximos passos | Faixa laranja com a pergunta da decisão, problema retomado acima, contato em cards |
| Composição de investimento ou custo | Gráfico em cascata com conectores tracejados e colchete de % no maior item |
| Projeção financeira | Curva de caixa acumulado com eixo, grade leve, sazonalidade nos dados e marcador do payback em cada cenário |
| Riscos | Matriz probabilidade × impacto com bolinhas numeradas e lista lateral com mitigação |
| Plano de implantação | Gantt com meses, barras por fase e losangos de marco |
| Resumo executivo | Achados numerados em frases completas à esquerda + painel escuro lateral com a recomendação e o número-chave |

Nunca use o mesmo tipo de visual em dois slides do mesmo deck, a não ser que sejam uma série explícita (I/II).

## Detalhes que fazem parecer humano
- **Números com precisão realista**: R$ 2.317, R$ 286,4 mil, TIR de 41,2%, n = 48. Arredonde só o que se arredonda de verdade.
- **Dados com textura**: curvas e séries com sazonalidade, quedas e variações; nada em linha reta perfeita.
- **Moldura padrão** (`template.md`) em todo slide de conteúdo, com o trecho-chave do título em negrito preto. A criatividade fica dentro da área de conteúdo.
- **Legenda de gráfico em itálico** logo abaixo do título ("Fluxo de caixa acumulado, em R$ mil, nos primeiros 36 meses").
- **Capa com equipe** em itálico pequeno (nomes dos membros) e local/data.
- **Anotações dentro do gráfico** (rótulo no ponto, colchete, seta), em vez de legenda separada.
- **Composição assimétrica**: painel lateral, gráfico ocupando 2/3, coluna estreita de comentário. Evite simetria de três colunas iguais.
- Arcos da ponte e fundo escuro só na capa, agenda e transições; conteúdo sempre em branco.

## Como construir
- Gere os slides com um script Python que calcula as coordenadas (escalas de gráfico, posições de rótulos). Veja o gerador de exemplo do deck de diagnóstico (não incluído) como modelo de funções (`P()` para texto fixo, `title()`, `foot()`, escalas `cx()`/`cy()`).
- SVG de página inteira (1920×1080) como primeiro filho do slide, para o desenho; depois a moldura; depois os textos como `<p>` fixos.
- Faça uma checagem visual local antes de publicar se houver Playwright: renderize cada seção numa página HTML simples e confira sobreposições. Na renderização local, o texto em fluxo pode aparecer escondido atrás de fundos fixos; no artefato isso não acontece.
