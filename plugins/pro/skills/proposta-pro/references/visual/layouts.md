# Receitas de layout

**Slides de conteúdo: moldura de `template.md` (fundo branco, Montserrat).** As receitas abaixo valem para capa, agenda, transição e encerramento, e os motivos (arco com numerais, chevrons, tabela) podem ser usados dentro da moldura, em fundo branco.

Canvas 1920×1080, margens de 128px (rodapé: padding inferior 160px, rodapé fixo em `bottom:56px`). Os HTML completos e aprovados de referência estão em `exemplos/contraproposta/`; parta deles para o desenho (aqui os slides saem em .pptx, então use só a geometria e as cores). Para PPTX, divida px por 144.

Regra de pintura no formato Slides: elementos de fundo fixos (foto, degradê, SVG de arcos) vêm **antes** do primeiro filho de fluxo.

## 1. Capa com foto — `exemplos/contraproposta/cover.html`
Foto `assets/bridge_night.jpg` cobrindo tudo → div fixo com `linear-gradient(90deg, rgba(14,14,14,0.97) 0%, rgba(14,14,14,0.9) 36%, rgba(14,14,14,0.4) 68%, rgba(232,101,10,0.5) 100%)` → logo branco em left 128 / top 112 (168×84) → em fluxo, centralizado na vertical: "Fluxo Consultoria" 28px, título 96px bold (quebra em 2 linhas), `<hr>` 620px branco 2px, subtítulo itálico 28px cinza.
Variação sem foto: fundo `#0E0E0E` + SVG de arcos na direita (ver receita 2).

## 2. Conteúdo escuro com arcos laterais — `exemplos/contraproposta/tese.html`, `exemplos/contraproposta/investimento.html`
SVG fixo em left 1380, 540×1080:
```
<path d="M 120 -10 C 260 280, 420 640, 330 1090" stroke="#F47B28" stroke-width="3"/>
<path d="M 185 -10 C 335 300, 475 640, 405 1090" stroke="#F7F6F3" stroke-width="1.5" stroke-opacity="0.7"/>
<path d="M 255 -10 C 395 320, 525 660, 470 1090" stroke="#F47B28" stroke-width="1.5" stroke-opacity="0.6"/>
<path d="M 335 -10 C 455 330, 565 700, 535 1090" stroke="#F7F6F3" stroke-width="1" stroke-opacity="0.35"/>
```
(todos `fill="none"`). Conteúdo limitado a 1240px de largura para não encostar nos arcos. Título 56px + `<hr>` `#3A3A3A`.
Bom para: tese/objetivos em 2 colunas com "01"/"02" laranja 96px e borda superior laranja 3px; números grandes; frase final em itálico pêssego.

## 3. Arco com numerais romanos sobre foto — `exemplos/contraproposta/permanece.html`
Foto + degradê escuro. SVG fixo left 0, 620×1080: círculo `cx=-260 cy=565 r=700` (branco, opacidade .55, 2px) e outro `r=760` (laranja, .45, 1.5px). Pontos sobre o arco para 4 itens:
| item | y | x do centro |
|---|---|---|
| I | 340 | 403 |
| II | 490 | 436 |
| III | 640 | 436 |
| IV | 790 | 403 |
Para 3 itens use y 380, 565, 750 → x 415, 440, 415. Círculos r=36, preenchimento `#141414`, borda branca 2px; o último (ou o destaque) preenchido `#E8650A`. Numeral: `<p>` fixo 72×72 centralizado no ponto, itálico 30px. Texto do item: div fixo em x+75, y−42, largura 1000: `<h3>` 36px bold + `<p>` 26px `#C9C6C0` (máx. 2 linhas).
Bom para: frentes de proposta, agenda, pilares, o que fica.

## 4. Tabela clara — `exemplos/contraproposta/sai.html`
Fundo `#F7F6F3`, título 56px, subtítulo de recorte 28px `#6B6964` logo abaixo (padrão consultoria), linha `#CFCCC6`. Tabela 26px, cabeçalho em `<tr style="background:#141414">` com texto `#F7F6F3` (a última coluna pode vir em laranja `#F47B28`), linhas alternadas `#ECEAE5`, 1ª coluna em `<b>`, coluna de "responsável/onde é tratado" em `#A84D0E`. Até 6 linhas. Logo escuro no rodapé.
Bom para: o que sai e por quê, comparação, consolidação financeira.

## 5. Faixa laranja de impacto — `exemplos/contraproposta/virada.html`
Fundo claro + `{{BRIDGE_GRAY}}` com `opacity:0.22`. Div fixo left 0, top 420, 1920×240, `#E8650A`, sombra `0 16px 48px rgba(0,0,0,0.28)`. Frase em `<p>` fixo do mesmo tamanho, 64–76px bold `#FFFDF9`, `line-height:240px`, centralizado. Até ~44 caracteres a 64px. Uma por deck, com pergunta de transição ou título de seção.
Variação do deck original (437): o slide anterior aparece esmaecido atrás da faixa.

## 6. Números + chevrons de prioridade — `exemplos/contraproposta/investimento.html`
Linha de 3 colunas: dois blocos de número (rótulo caixa alta 24px → valor antigo riscado 32px cinza → valor novo 112px bold laranja) + coluna de lista curta com borda esquerda `#3A3A3A`.
Chevrons: SVG fixo left 128, top 640, 1240×100, polígonos de 316 de largura a cada 308px:
`0,0 280,0 316,50 280,100 0,100` (primeiro) e `x,0 x+280,0 x+316,50 x+280,100 x,100 x+36,50` (demais, x = 308, 616, 924). Cores na ordem `#E8650A #F07C2E #F29A63 #F5BDA1`. Número 44px bold `#141414` centralizado em cada; rótulo 28px branco embaixo (top 760, largura 270).
Para 5 etapas: largura 252, passo 247.

## Outros padrões do deck original (desenhe a partir da imagem de referência)
- **Agenda com símbolo Fx** grande à esquerda e lista de numerais em quadrados (002, 069).
- **Números grandes em 3 colunas** com ícone de linha e legenda (213).
- **Cenários / planos** em 3 colunas com cabeçalho colorido e número grande (215, 219).
- **Círculos concêntricos TAM/SAM/SOM** (160).
- **Gráfico de barras laranja** com última barra destacada e CAGR anotado (288).
- **Dado central** (número grande + gráfico de barras por coordenação) (409).
- **Pilares 3D** numerados (424).
- **Capa de conclusão / obrigado** com foto da ponte e degradê laranja (441, 443).

## Visuais de projeto (ver `criatividade.md`)
Mapa com bolhas (`mercado.html`), citação + barras (`demanda.html`), régua de preço (`concorrencia.html`), diagrama em corte (`operacao.html`), cascata (`investimento_cascata.html`), curva de caixa (`financas_curva_caixa.html`), matriz de risco (`riscos.html`), Gantt sobre foto (`recomendacao.html`), sumário com painel lateral (`sumario_executivo.html`).
