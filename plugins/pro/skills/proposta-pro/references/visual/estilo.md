# Estilo visual Fluxo

Extraído do SlideDeck_Fluxo_3_0.pptx. Tudo aqui tem origem em slides reais; confira em `referencia/destaques/`.

## Paleta
| Uso | Hex |
|---|---|
| Fundo escuro | `#0E0E0E` |
| Fundo claro | `#F7F6F3` |
| Laranja linhas e destaques em texto | `#F47B28` |
| Laranja preenchimento (faixas, chevrons, com texto branco) | `#E8650A` |
| Laranja intermediário | `#F07C2E`, `#F29A63` |
| Pêssego (degradês, itálico de destaque no escuro) | `#F5BDA1` |
| Texto secundário no escuro | `#C9C6C0`, `#BDBAB4` |
| Rótulos no escuro | `#A8A59F` |
| Rodapé no escuro | `#8C8A85` |
| Linhas divisórias no escuro | `#3A3A3A` |
| Texto principal no claro | `#141414` |
| Destaque laranja escuro no claro (contraste ok) | `#A84D0E` |
| Divisória no claro | `#CFCCC6` |
| Banda de tabela no claro | `#ECEAE5` |

Laranja é tempero, não fundo: no máximo uma faixa ou um bloco laranja forte por slide. Nada de azul, verde ou roxo (exceção: cores de coordenação quando o dado exige, como CCE/PRO/MNP/QAB/ACE).

## Tipografia
- **Montserrat** para tudo, como no modelo de slide do usuário (`template.md`).
- Escala fixa (canvas 1920×1080): capa 96px bold · título de slide de conteúdo 46px peso 400 com trecho-chave em `<b>` preto · título de bloco 28–36px bold · corpo 24–30px · rótulos, fontes e página 24px.
- Números de destaque: 96–112px bold laranja.
- Rótulos pequenos em CAIXA ALTA com `letter-spacing:2px`.
- Itálico só para: numerais romanos, subtítulo de capa, frase de fechamento em pêssego.

## Motivos visuais (a assinatura da Fluxo)
1. **Arcos finos** (cabos da Ponte do Saber): 3 a 4 curvas verticais, alternando laranja `#F47B28` (2–3px) e branco com opacidade (1–1,5px), presas na lateral direita ou entrando pela esquerda. Ver 001, 008, 012.
2. **Arco com numerais romanos**: grande circunferência entrando pela esquerda, círculos de 72px com borda branca e numerais em itálico, títulos à direita de cada círculo. Ver 004, 025, 148, 423.
3. **Foto da ponte à noite** com degradê preto → laranja da esquerda para a direita. Capas, transições, conclusão. Ver 405, 423, 443.
4. **Faixa laranja de impacto** atravessando o slide inteiro sobre um fundo claro esmaecido, frase curta em branco bold: pergunta de transição ou título de seção ("Como vamos puxar a corda para que o peso suba"). Ver 349, 437, 097.
5. **Chevrons em degradê** (escuro → pêssego) para processos e prioridades, número dentro, rótulo embaixo. Ver 420.
6. **Moldura padrão de conteúdo** (`template.md`): título em cima, linha preta, logo à direita, linha inferior com fontes e página. Fundo branco.
7. **Logo**: branco em fundo escuro, preto em fundo claro; canto superior esquerdo na capa, canto inferior ou superior direito no conteúdo.

## Anti-cara-de-IA (checklist obrigatória)
Falhou um item, corrija.
- [ ] Nenhum card com borda arredondada + sombra + ícone em cima + título + 3 linhas, repetido em grade 3×2. Esse é o visual genérico de IA. Prefira tabela, arco, números grandes, chevrons ou colunas separadas por linha fina.
- [ ] Nenhum emoji, nenhum ícone decorativo sem função.
- [ ] Nenhum degradê roxo/azul, nenhum glassmorphism, nenhuma "pílula" colorida de tag espalhada.
- [ ] Textos passaram pela revisão de `linguagem.md` (sem "não é X, é Y", personificações, frases de efeito ou slogans).
- [ ] Títulos seguem a mesma gramática do início ao fim.
- [ ] Nenhum parágrafo com mais de 2 linhas no slide; o resto foi para as notas.
- [ ] Números e nomes vêm da conversa ou dos documentos do usuário; nenhum inventado.
- [ ] Pelo menos dois motivos da assinatura Fluxo aparecem no deck (arcos, arco com numerais, foto da ponte, faixa laranja, chevrons).
- [ ] Todo slide de conteúdo usa a moldura de `template.md` (branca na maioria, escura em um ou dois momentos de peso); título apoiado na linha superior (posição fixa).
- [ ] `scripts/validar_slides.py` sem problemas e nenhuma sobreposição na renderização.
- [ ] Não há dois slides seguidos com o mesmo tipo de visual.
- [ ] Alinhamento à esquerda; o título fica sempre na margem superior, nunca centralizado com o corpo (exceção: faixa de impacto).
- [ ] Rodapé da moldura: "Fontes: …" à esquerda e "Fluxo Consultoria  N" à direita.
