---
name: "proposta-pro"
description: "Monta a proposta comercial de PRO (Fluxo) em PPT editável (PDF só se pedirem) no padrão visual da Fluxo (Montserrat; fundo #0E0E0E ou #FFFFFF; laranja #F47B28 e #E8650A), a partir de um md de estrutura e de qualquer fonte que traga as informações (ficha do diagnóstico, transcrição, anotações). Use quando pedirem proposta, apresentação de escopo ou contraproposta de projeto de Processos ou Negócios. Não calcula prazo nem preço; se faltar campo, devolve perguntas."
---

# proposta-pro (v0.8, 2026-12-15)

Monta o PPT da proposta de PRO. Só organiza e apresenta: prazo, equipe e preço vêm do dimensionamento ou do que o consultor informar. Nunca inventa número, equipe, prazo, preço, cliente anterior ou fala de cliente.

As regras visuais e de linguagem estão em `references/visual/`. Esta skill acrescenta o conteúdo fixo da proposta de PRO.

## Fluxo

1. **Partir da estrutura do dimensionamento.** O `dimensionamento-pro` entrega o arquivo `Estrutura da proposta - <cliente>.md`; a `precificacao-pro` preenche o Investimento depois da validação do dimensionamento; a `calculadora-roi-pro` fornece a conta do custo da dor e o payback (seção `Custo da dor`). Esta skill revisa a escrita, valida e gera; não refaz prazo, preço, escopo nem critérios. Sem esses arquivos, peça as skills antes; só monte o md aqui (por `references/md-estrutura.md` e `references/entradas.md`) se o consultor pedir, e avise que prazo e preço ficam PENDENTES. **A proposta só é apresentada ao decisor**: confirmar `decisor` e `data_retorno` no Meta (aviso, não trava). **Linguajar:** usar os jargões e termos do cliente (campo `linguajar` do dimensionamento) em todo texto voltado a ele. Sem a revisão do coordenador de negócios, a proposta não sai.
2. **Conferência de entrada.** Rode `python3 scripts/validar_proposta.py estrutura.md`.
   - `BLOQUEIO`: falta o impacto da dor (custo em reais com a conta aberta, ou risco). Pergunte e não gere.
   - `ERRO` e `PENDENTE`: faça todas as perguntas de uma vez, numeradas e agrupadas por assunto, pela rota de cada campo. Sem resposta, o campo vira PENDENTE visível no slide, nunca número inventado. Sugira rodar o dimensionamento para prazo, fases e preço, sem bloquear.
3. **Ler as regras de escrita e de visual**, antes de redigir títulos e textos e antes de gerar: `references/visual/linguagem.md` (seções 1 e 5), `template.md`, `estilo.md`, `criatividade.md`, `requisitos.md`. Abra também 2 ou 3 imagens de `references/visual/destaques/` para ver o padrão.
4. **Escolher a variação de roteiro** (A a D, `references/variacoes.md`) pelo campo `variacao`. Os slides são os mesmos; muda o destaque e o conteúdo (`references/slides.md`).
5. **Gerar:** `python3 scripts/gerar_pptx.py estrutura.md proposta.pptx` (acrescente `--pdf` só se o usuário pedir o PDF). O PPT leva **notas do apresentador** em cada slide (padrão do playbook, reunião 3), que o md pode substituir. Só o que está no md entra nos slides. Marque o trecho-chave de cada título com `**negrito**`.
6. **Revisão final (obrigatória):** validador de novo; checklist de `requisitos.md` em cada slide; checklist anti-cara-de-IA de `estilo.md`; revisão de `linguagem.md` seção 5 em todo texto. Rode `python3 scripts/qa_pptx.py proposta.pptx` (texto fora do canvas, sobreposição, texto que não cabe; a lista deve sair vazia). Renderize (`soffice --headless --convert-to pdf`), abra as imagens e procure o que o script não pega: rótulo cruzando linha, quebra de linha a mais, desenho sobre legenda. Corrija só o que falhou, até duas rodadas.
7. **Entregar** o .pptx; mostrar no chat o texto de cada slide (título e corpo, em ordem) e a lista curta dos campos PENDENTES.

## Regras

- No máximo 13 slides, na ordem do playbook (capa e agenda, situação e desafios, voz do cliente, custo da dor e por que agora, Problem Statement, como vamos resolver, ferramentas e artefato, cronograma, resolução e gestão da mudança, indicador e Retorno de 60 dias, quem somos e case, investimento, próximos passos). Anexos em PDF, enviados no mesmo dia e não apresentados: recorte detalhado, premissas do ROI, fora de escopo e condições gerais (`references/slides.md`).
- **Valor depois da entrega:** a proposta vende o resultado e mostra o que vem depois (medição, uso, fidelização), não a ferramenta. Voz do cliente: 3 a 5 falas literais, com fonte. Custo da dor: exatamente a conta que o cliente aceitou no aprofundamento, vinda da calculadora de ROI.
- Terminar pedindo a decisão: qual opção e qual data de início.
- Problem Statement e impacto da dor são bloqueantes: sem um deles, a proposta não é gerada. O Problem Statement é destacado: a frase principal é o destaque grande, em slide de fundo escuro. Retorno de 60 dias obrigatório.
- Investimento sempre em três opções, com os nomes das fases: **Exploração**, **Construção** (recomendada por padrão, card escuro) e **Resolução**; cumulativas; condições comerciais só nesse slide.
- Gestão da mudança em cinco passos (entender por que mudar, querer mudar, saber como, conseguir fazer, manter), cada um com quando acontece e o que fazemos neste cliente, no slide de fases (`references/slides.md`, seção 5).
- Último slide pede a decisão (qual opção e qual data de início): passos datados à esquerda e painel laranja com o que precisamos do cliente; nunca termina em "Obrigado".
- Prazo, fases e o próprio `estrutura.md` vêm da skill `dimensionamento-pro`; o preço, da `precificacao-pro`; o custo da dor e o payback, da `calculadora-roi-pro`.
- No máximo duas linhas por parágrafo no slide; o resto vai para as notas. Laranja é tempero: um bloco forte por slide.
- Cada slide de conteúdo tem visual próprio para o seu dado; nenhum tipo de visual se repete (`criatividade.md`).
- Falas do cliente entram literais, com fonte. Sem fonte, não entram.
- Personalização com materiais do cliente é opcional e limitada (`references/visual.md`).

## Próximo passo (dizer sempre ao final da resposta)
Ao entregar, diga sempre qual é o próximo passo, qual a próxima skill e o que precisa estar pronto antes de rodá-la. Ordem do fluxo: `dimensionamento-pro` → `calculadora-roi-pro` → reunião de Aprofundamento e ROI → `precificacao-pro` → `proposta-pro` → reunião de Proposta.
- **Antes de apresentar:** o coordenador de negócios revisa a proposta (nenhuma proposta sai sem essa revisão), os campos PENDENTES são resolvidos e o gerente marca a reunião de Proposta. A proposta só é apresentada ao decisor.
- **Opção A, o cliente pede ajuste de escopo ou prazo:** `dimensionamento-pro`, depois `precificacao-pro` e esta skill de novo.
- **Opção B, o cliente pede o PDF:** rodar `gerar_pptx.py` com `--pdf`.
- **Depois da decisão do cliente:** handover para o coordenador de CS; ao fim do projeto, registrar planejado × real com `dimensionamento-pro/scripts/calibrar.py`.
