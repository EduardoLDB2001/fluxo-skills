---
name: "calculadora-roi-pro"
description: "Gera a calculadora de ROI de PRO (Fluxo): uma página HTML visual, no design system da Fluxo, que mostra quanto a dor custa e quanto cada opção devolve, com premissas à vista e editáveis na tela, payback e o custo de não fazer nada em 12 meses. É a peça do aprofundamento e depois vira o slide de impacto da proposta. Use quando pedirem a calculadora de ROI, o artefato de ROI, a conta do retorno ou a peça para a reunião de aprofundamento."
---

# calculadora-roi-pro (v1.1, 2026-12-15)

Gera uma página HTML única (`scripts/gerar_roi.py`) que o gerente apresenta na tela no aprofundamento. O coordenador de negócios monta a peça; o gerente conduz. Depois da reunião, o cliente recebe o link com os números ajustados.

## Entradas e quando rodar
- Saída **validada** da skill `dimensionamento-pro` (tabela de premissas de ROI, fluxos, trilha, cenários) e o pacote do diagnóstico (custo da dor, como contornam hoje, falas, evento crítico). **Só gerar depois de validar essas saídas**; a calculadora usa a versão atualizada.
- Segunda rodada (depois do aprofundamento): atualizar com as premissas aceitas pelo cliente e, se já houver, o preço de cada opção vindo da `precificacao-pro` (para o payback). Sem preço, a página mostra "após a validação" e não fala de preço.

## Regras da peça
- **Premissas** com a fonte de cada uma: *cliente disse*, *estimativa* ou *benchmark*. Só números do cliente ou estimativas marcadas; premissa sem fonte não entra (o script recusa).
- **Custo da dor** com a conta aberta (horas × custo da hora × 4,33; erros × custo do erro; multas, vendas perdidas). Nunca um número solto. Explorar também desgaste da equipe e risco, quando houver número.
- **Ganho por opção:** redução esperada do custo em cada opção, **começando conservador**. A Exploração avulsa não tem ganho monetizado direto: o ganho é indireto, a decisão (`indireto: true`).
- **Percentuais de redução:** use a faixa combinada com a coordenação para a trilha; não invente na hora. Se o usuário não informar a faixa, pergunte e deixe a opção sem `reducao` no JSON: a página mostra o campo de percentual vazio ("informe a redução") e o gerente digita o valor na tela, na reunião; o ganho mensal e o payback aparecem quando houver percentual (e preço, no payback). A Exploração (`indireto: true`) nunca tem ganho em reais.
- **Payback** = preço da opção ÷ ganho mensal. Mostrar também quanto custa não fazer nada em 12 meses.
- Payback acima de 12 meses em Exploração + Construção: rever o recorte ou recomendar só a Exploração; não forçar a conta (a página avisa).
- Visual, não planilha: números grandes, o custo de não fazer nada em 12 meses e o payback; premissas em campos que o gerente ajusta na tela. Design: Montserrat, fundo #0E0E0E, laranja #F47B28 e #E8650A, sem enfeite.
- Usar o **linguajar do cliente** nos rótulos das premissas e das linhas, e as falas literais dele (com fonte).
- Os preços do exemplo do playbook (R$ 25.200, R$ 37.100) são só ilustração; não dar ênfase ao preço na peça.

## Procedimento
1. Ler o dimensionamento validado e o pacote. Montar o JSON (`exemplos/compras-pme-ficticio.json`): `premissas`, `linhas`, `opcoes`, `falas`, `evento_critico`.
2. `python3 scripts/gerar_roi.py entrada.json "Calculadora de ROI - <cliente>.html"`. Corrigir os ERRO (premissa sem fonte, fator inexistente).
3. Abrir a página, mudar uma premissa e conferir que o resultado muda; conferir a conta de cabeça uma vez.
4. Entregar o HTML e listar as premissas marcadas como estimativa, para o gerente confirmar com o cliente na reunião.
5. Depois da reunião: atualizar as premissas aceitas e gerar a versão final, que alimenta o slide de custo da dor e payback da proposta.

## Preparação do aprofundamento
Junto com a calculadora, gerar o material de preparação da reunião: (1) roteiro curto com a calculadora, o mapa macro (SIPOC e fluxo macro de cada fluxo) e as perguntas que faltaram; (2) **checklist de recorte e dados** com os dez temas (fluxos e fronteiras, donos e agenda, sistemas, dados e linha de base, campo e visita, ambiente de IA, integração e software, dono da mudança, restrições, indicador e meta), pré-preenchido e só com os itens em aberto; a versão validada na reunião atualiza o dimensionamento e a precificação. Saída obrigatória da reunião: premissas de ROI aceitas, recorte de fluxos, trilha e marcha, rota definida e data da proposta. Pergunta que a reunião responde: "O ROI se sustenta com o número do cliente, e o que exatamente vamos resolver?". Ao fim, marcar a data da próxima reunião.
Depois da reunião: a decisão da rota (padrão, Sistema ou Exploração primeiro) é do gerente e do coordenador de negócios; a skill dá insumos e sugestão. Em seguida: refinar o dimensionamento, atualizar o ROI, rodar a precificação e montar a proposta.

## Próximo passo (dizer sempre ao final da resposta)
Ao entregar, diga sempre qual é o próximo passo, qual a próxima skill e o que precisa estar pronto antes de rodá-la. Ordem do fluxo: `dimensionamento-pro` → `calculadora-roi-pro` → reunião de Aprofundamento e ROI → `precificacao-pro` → `proposta-pro` → reunião de Proposta.
- **Agora:** conduzir o aprofundamento com a calculadora. Anotar premissas aceitas, recorte, trilha, marcha e rota, e marcar a data da proposta.
- **Opção A, o recorte, a trilha ou a marcha mudaram na reunião:** atualizar o JSON do dimensionamento e rodar `dimensionamento-pro` de novo, depois `precificacao-pro`. Antes: registrar o que mudou e ter a versão aprovada pelo coordenador de negócios.
- **Opção B, só as premissas mudaram:** atualizar as premissas aceitas nesta calculadora e seguir para `precificacao-pro`. Antes: dimensionamento aprovado (perguntas respondidas e revisão do coordenador de negócios).
- **Depois do preço:** rodar esta skill de novo com o `preco` de cada opção, para mostrar o payback; o resultado alimenta o slide de custo da dor da `proposta-pro`.
