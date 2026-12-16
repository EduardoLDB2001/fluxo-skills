# Alterações do plugin `pro`

## 2026-12-16.1 (documentos no chat)
- Cada skill mostra no chat o conteúdo dos documentos que gera (dimensionamento e estrutura da proposta; preço e revisão; conta aberta da calculadora; texto dos slides da proposta), além de entregar o arquivo. `dimensionamento-pro` e `calculadora-roi-pro` v1.2.1; `precificacao-pro` e `proposta-pro` sem mudança de versão funcional.

## 2026-12-15.6 (calculadora de ROI: ganho por efeitos sobre as premissas do cliente)
- **`calculadora-roi-pro` v1.2:** o ganho de cada opção deixa de ser um percentual de redução e passa a vir dos **efeitos** da opção sobre as premissas do cliente (de X para Y, com fonte e motivo). O ganho é o custo de hoje menos o custo com os números "depois"; o percentual aparece só como resultado. O "depois" sai da meta do indicador sempre que possível. Linhas de custo aceitam fatores, complemento (1 − taxa) e diferença (por exemplo, conversão rápida − conversão de hoje). `reducao` solta, opção sem efeitos e efeito sem fonte ou motivo são recusados. Novo `scripts/esqueleto_roi.py`, que monta o esqueleto a partir da entrada do dimensionamento (premissas, falas, evento crítico, opções, entregáveis) para a peça nascer do contexto do cliente. Novo exemplo comercial (volume, conversão, ticket, margem).
- **`dimensionamento-pro`:** o exemplo fictício ganhou `premissas_roi`, que o esqueleto da calculadora lê.

## 2026-12-15.5 (próximo passo em toda skill)
- Cada skill termina dizendo o próximo passo, a próxima skill e o que precisa estar pronto antes dela, com as opções (seção "Próximo passo" no `SKILL.md`; os documentos do dimensionamento e da precificação também trazem a seção). README do plugin com a ordem de uso e o que fazer antes de cada skill. Removida uma linha interna que ainda aparecia na seção de pontos em aberto do dimensionamento.

## 2026-12-15.4 (calculadora de ROI: redução editável)
- **`calculadora-roi-pro` v1.1:** o percentual de redução de cada opção passa a ser um campo editável na tela. Antes, uma opção sem `reducao` no JSON mostrava ganho sem valor. Agora aparece "informe a redução" e o ganho mensal, as barras e o payback se atualizam ao digitar o percentual. Opção com `reducao` no JSON continua igual.

## 2026-12-15.3 (pontos em aberto saem das skills)
- Removidos das skills, das saídas e dos documentos do plugin os marcadores de decisão em aberto e os textos sobre decisões ainda em validação (régua, margem, arredondamento, ponta da faixa, fonte dos cards). Essas decisões ficam com a coordenação. Permanece só o status `aberto` das informações do cliente (por exemplo, Problem Statement sem resposta), que bloqueia a proposta quando falta o custo da dor.

## 2026-12-15.2 (decisões da coordenação: piso, desconto e margem)
- **`precificacao-pro` v1.1:** valor padrão por consultor por semana passa de R$ 1.500 para **R$ 900** (piso). O piso é real: o script para se o valor efetivo ficar abaixo de R$ 900, e a revisão lembra que nenhum desconto leva o valor abaixo dele. Novo `--margem` (recomendado 10%), somado sobre o valor por semana pelo coordenador de negócios e pelo gerente.
- **`dimensionamento-pro`:** o Problem Statement é descrito como rascunho gerado após o diagnóstico e validado no aprofundamento (o fluxo já fazia isso; agora está escrito).

## 2026-12-15.1 (régua v1.2 e playbook v1.1; plugin criado no repositório)
- **`dimensionamento-pro` v1.2:** reescrita pela régua v1.2. Não calcula mais preço. Pontuação de complexidade por fluxo (quatro fatores), três cenários (otimista, provável, conservador), prazo contratual arredondado para cima, SIPOC, artefato de uso por trilha, risco de 4ª marcha, premissas de ROI, perguntas e pedido de revisão ao coordenador de negócios. Saída `resultado.json` para as outras skills. Novo `scripts/calibrar.py`. Sem transcrição, avisa e não trava.
- **`precificacao-pro` v1.0 (nova):** separada do dimensionamento. Só roda com o dimensionamento aprovado. Três opções, conta aberta, parcelas, Exploração avulsa +50%, Resolução 1,5 e 0,75 consultor-equivalente, checklist do coordenador de negócios e preenchimento do Investimento da proposta.
- **`calculadora-roi-pro` v1.0 (nova):** HTML único com premissas editáveis e fonte obrigatória, custo da dor com conta aberta, payback por opção e custo de não fazer nada em 12 meses. Inclui a preparação do aprofundamento e o checklist de recorte e dados (dez temas).
- **`proposta-pro` v0.8:** slides de Voz do cliente e Custo da dor, notas do apresentador padrão do playbook em todos os slides, PDF só sob pedido (`--pdf`), avisos de decisor e data de retorno ausentes, limite de 13 slides.
- Caso de regressão do dimensionamento passou de 7 + 6 para **8 + 6 semanas**, pela mudança da régua (Média 1,25 sem; análise crítica 1,75).
