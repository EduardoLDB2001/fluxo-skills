# Moldura padrão dos slides de conteúdo

Imagem de referência em `modelo_slide_conteudo.png`, nesta pasta. **Todo slide de conteúdo usa esta moldura, em fundo branco ou na variação escura.** O padrão é branco; a variação escura entra nos slides que pedem peso visual (Problem Statement e próximos passos, na proposta de PRO). Capa e fechamento também podem usar fundo escuro, foto da ponte e arcos.

## Geometria (canvas 1920×1080)
| Elemento | Posição e estilo |
|---|---|
| Fundo | `#FFFFFF` (variação escura: `#0E0E0E`, ver abaixo) |
| Fonte | **Montserrat** (Google Fonts) em todo o deck |
| Título | Caixa fixa left 60, top 24, 1580×116 com `display:flex;flex-direction:column;justify-content:end` e o `<h2>` dentro (46px, peso 400, `line-height:1.15`, `#141414`). O título fica sempre apoiado na linha, com 1 ou 2 linhas. Trecho-chave em `<b>` **preto**. Máximo 2 linhas. **Não mude essa posição.** |
| Logo | Logo escuro em left 1713, top 36, 155×76, `object-fit:contain` |
| Linha superior | div left 60, top 154, largura 1800, altura 2, `#141414` |
| Legenda do gráfico (opcional) | `<p>` left 62, top 170, 24px itálico `#6B6964` |
| Área de conteúdo | da linha + ~90 até ~990, x de 64 a ~1730. Centralize o conteúdo na vertical dessa área; não deixe um vazio grande embaixo. |
| Linha inferior | div left 60, top 1018, 1800×2, `#141414` |
| Fontes | `<p>` left 37, top 1032, 24px: `<i>Fontes:</i> <i>[origem dos dados]</i>`. Sem fonte, deixa só "Fontes:" |
| Página | `<p>` left 1500, top 1032, largura 350, 24px, alinhado à direita: `Fluxo Consultoria&nbsp;&nbsp;&nbsp;N` |

Section: `background:#FFFFFF;color:#141414;font-family:'Montserrat', sans-serif;padding:60px;display:flex;flex-direction:column`. Todo o resto é fixo (`position:absolute`). O SVG de página inteira do desenho vem primeiro; depois a moldura; depois os textos do conteúdo.

Use `justify-content:end` (nunca `flex-end`, que não existe no formato).

## Variação escura (não fazer sempre igual)
A moldura também existe em versão escura: fundo `#0E0E0E` (ou foto da ponte com degradê), título, linhas e rodapé em `#F7F6F3`, logo branco. Use em slides que pedem peso visual: **Problem Statement**, próximos passos e decisão, fechamento. Um deck só de slides brancos fica monótono; um ou dois slides escuros nos momentos certos dão ritmo.

## Código de referência
A função `template()` em o gerador de exemplo do deck de diagnóstico (não incluído) monta a moldura (clara ou escura, com `keepdark=True`). Use esse gerador como ponto de partida: as funções `title()`, `foot()` e `sec()` guardam título, legenda, fonte e página e montam o slide; `P()`/`D()`/`SVG()` aplicam o deslocamento `OFF` do conteúdo.

## Cores do conteúdo em fundo branco
Texto `#141414`, secundário `#4A4843`, legendas e rótulos `#6B6964`, grades `#E6E3DE`, divisórias `#CFCCC6`, barras neutras `#BDBAB2`, destaque `#E8650A` (com `#F08A47`, `#F2A673`, `#F5BDA1` como escala), laranja escuro para texto pequeno `#A84D0E`.
