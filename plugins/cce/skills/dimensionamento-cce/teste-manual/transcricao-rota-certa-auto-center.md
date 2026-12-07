# Fluxo <> Rota Certa Auto Center: diagnóstico (TRANSCRIÇÃO FICTÍCIA PARA TESTE)

> Material inventado para testar a skill dimensionamento-cce. Empresa, pessoas e números são fictícios.

## Resumo

**Data:** 02/12/2026
**Participantes:** Bruno Teixeira (Fluxo), Camila Reis (Fluxo), Leandro Moura (Rota Certa), Patrícia Moura (Rota Certa)

### Contexto da Reunião
A Rota Certa é uma oficina mecânica com duas unidades no Distrito Federal, Taguatinga e Águas Claras. Hoje as ordens de serviço ficam em papel e em uma planilha, os orçamentos são aprovados por WhatsApp e os clientes ligam para saber do carro. A Fluxo conversou sobre um sistema web para o cliente acompanhar e aprovar o serviço e para a oficina gerir as ordens.

### Pontos Principais
- Sistema para a oficina abrir e acompanhar ordens de serviço, por unidade.
- Cliente aprova o orçamento por um link e acompanha o carro.
- Mecânicos registram diagnóstico e peças em tablet.
- Integração com o sistema da concessionária parceira para consultar peças.
- Aplicativo publicado nas lojas de aplicativos para iOS e Android.
- Emissão de nota fiscal eletrônica pelo sistema.

### Próximos Passos
- Fluxo envia proposta com prazo e valor.
- Leandro envia o manual de marca e a planilha atual de ordens de serviço.

---

## Tudo

Meeting Title: Fluxo <> Rota Certa Auto Center: diagnóstico
Date: 2026-12-02
Meeting participants: Bruno Teixeira, Camila Reis, Leandro Moura, Patrícia Moura

Transcript:

Me: Bom dia, pessoal. Obrigado por separarem esse tempo. Eu sou o Bruno, aqui do projeto de software da Fluxo, e essa é a Camila. Hoje é uma conversa de entendimento: a gente ainda não fala de prazo nem de valor, primeiro a gente quer entender a operação de vocês.

LEANDRO: Bom dia, Bruno, bom dia, Camila. A Patrícia está comigo, ela cuida da operação das duas unidades e conhece o dia a dia melhor do que eu.

PATRÍCIA: Bom dia. Pode perguntar, já aviso que o Leandro vai querer colocar tudo no sistema.

Me: Que bom, é melhor começar grande e a gente corta junto. Como funciona hoje, desde o cliente chegar?

PATRÍCIA: Hoje o cliente liga ou manda mensagem para agendar. A recepção anota na planilha, que é compartilhada, só que a planilha de Taguatinga e a de Águas Claras são separadas. Quando o carro chega, abrimos uma ordem de serviço no papel, em três vias. O mecânico faz o diagnóstico, escreve no papel o que precisa trocar, a recepção digita o orçamento e manda no WhatsApp do cliente. O cliente responde "pode fazer" ou "tá caro", e a gente anota.

LEANDRO: E aí vem o problema. O cliente aprova o orçamento por mensagem, depois diz que não aprovou aquela peça. Já tivemos briga por causa disso, e a mensagem se perde no meio de cinquenta conversas.

CAMILA: Quantos carros vocês atendem por semana?

PATRÍCIA: Em Taguatinga uns quarenta, em Águas Claras uns vinte e cinco, que é mais nova. Quando abrir o sábado inteiro em Águas Claras deve subir.

Me: E o que mais dói hoje, de verdade?

PATRÍCIA: Três coisas. Uma, o cliente ligando para perguntar se o carro está pronto, a recepção para de atender para responder isso. Duas, a aprovação do orçamento, que o Leandro falou. Três, eu não consigo saber quanto cada unidade faturou na semana sem juntar duas planilhas na mão.

LEANDRO: Eu acrescento uma quarta, o mecânico perde tempo voltando na recepção para pedir para alguém lançar a peça. Eu queria que ele mesmo lançasse no tablet.

Me: Vamos por partes. Começando pelo cliente. Como vocês imaginam o cliente usando isso?

LEANDRO: Eu não quero que ele baixe aplicativo. Eu tenho cliente de sessenta anos. Eu quero mandar um link no WhatsApp, ele abre, vê o orçamento, aprova ou recusa cada item e vê em que etapa o carro está.

CAMILA: Esse link seria sempre o mesmo para cada carro ou um novo para cada ordem de serviço?

PATRÍCIA: Um por ordem de serviço. Mas seria bom o cliente poder entrar depois e ver o histórico dos serviços do carro dele, as datas e a quilometragem.

Me: Então o cliente teria também um acesso com histórico. Como ele entraria? Telefone, e-mail?

PATRÍCIA: Eu acho que telefone, com um código por mensagem. Cliente não lembra senha.

LEANDRO: Pode ser. Não sei, deixo para vocês sugerirem.

Me: Certo. E o cliente agendaria sozinho também?

LEANDRO: Sim. Ele escolhe a unidade, o serviço, o dia e o horário que tiver vaga. Se for revisão, troca de óleo, freio, essas coisas. O diagnóstico, quando ele não sabe o que o carro tem, a gente marca como avaliação e ele escolhe só o horário.

CAMILA: O horário disponível vem de onde? Cada unidade tem um limite de carros por hora?

PATRÍCIA: Tem. Taguatinga tem quatro elevadores, então quatro carros ao mesmo tempo. Águas Claras tem dois. Eu quero poder mudar isso, por exemplo, se um elevador quebra.

Me: Entendi, o limite por unidade editável. E quando o cliente chega, quem abre a ordem de serviço?

PATRÍCIA: A recepção. Ela busca o cliente pela placa, se não existir cadastra, confere o agendamento e abre a ordem. Eu queria que a recepção só visse a própria unidade.

LEANDRO: E eu e a Patrícia vemos as duas.

Me: Então a recepção vê só a própria unidade, e vocês dois veem tudo. E o mecânico?

PATRÍCIA: O mecânico vê as ordens da unidade dele que estão atribuídas a ele. Ele abre no tablet, registra o diagnóstico, tira foto do problema, e lança as peças e o serviço que precisa fazer. Isso vira o orçamento.

CAMILA: A foto é importante para o cliente?

LEANDRO: Muito. Cliente confia mais quando vê a peça desgastada. Eu quero que a foto vá junto no orçamento.

Me: Quantas fotos, mais ou menos, por ordem?

PATRÍCIA: Duas, três. Às vezes mais, mas é raro.

Me: Quem confere o orçamento antes de ir para o cliente?

PATRÍCIA: A recepção revisa e envia. Eu queria que ela pudesse ajustar o preço, dar um desconto pequeno, mas desconto grande precisa de mim.

LEANDRO: Isso mesmo. Acima de cinco por cento, só eu ou a Patrícia.

Me: Anotado. E depois que o cliente aprova?

PATRÍCIA: O mecânico recebe o aviso que foi aprovado, executa e vai mudando a etapa: em serviço, finalizando, pronto. Quando fica pronto, o cliente recebe um aviso.

CAMILA: Esse aviso precisa ser por WhatsApp ou pode ser pelo próprio link?

LEANDRO: Eu queria WhatsApp, é o que ele olha. Mas se for complicado, no começo pode ser SMS ou e-mail. Automático, de qualquer jeito. Não quero a recepção mandando um por um.

Me: Perfeito. Pagamento: o cliente paga na oficina ou pelo link?

PATRÍCIA: Hoje paga no balcão, cartão ou Pix. Eu queria que ele pudesse pagar pelo link também, Pix e cartão, porque muita gente já paga antes de buscar o carro.

CAMILA: Vocês já têm algum serviço de pagamento contratado?

PATRÍCIA: Temos uma maquininha, mas para o online não sei. Vocês indicam.

Me: Tudo bem, a gente leva essa pergunta. E nota fiscal? O resumo da ferramenta de notas costuma pegar isso.

LEANDRO: A nota quem emite é o contador, por fora, no fim do dia. Não precisa estar no sistema, só quero que o sistema gere um relatório do que foi pago para eu mandar para ele.

Me: Ótimo, então nota fiscal fica de fora, e o relatório de pagamentos entra. Agora o painel de vocês. O que querem ver?

PATRÍCIA: Por unidade e geral: quantas ordens abertas, quantas finalizadas na semana, faturamento, tempo médio entre abrir e fechar, e quantos orçamentos foram aprovados, que eu quero saber a taxa. Eu queria filtrar por unidade e por período.

LEANDRO: E um ranking dos serviços que mais vendem. E exportar para planilha.

Me: Isso é bastante. Vamos priorizar depois. Tem algo que vocês queriam e talvez não seja essencial no começo?

LEANDRO: O estoque de peças. Hoje a gente compra a peça quando o orçamento é aprovado, mas algumas peças a gente deixa em estoque, filtro, óleo, pastilha. Eu queria controlar entrada e saída e ser avisado quando acabar.

PATRÍCIA: Isso eu deixaria para a segunda fase. Primeiro o fluxo de ordem de serviço, depois o estoque. Já temos muita coisa.

LEANDRO: Pode ser. Mas eu queria que o sistema já deixasse a porta aberta.

Me: Só para registrar: estoque fica como segunda fase, e a gente avalia na proposta se cabe junto. Sobre a concessionária parceira, o resumo menciona uma integração. O que é isso?

LEANDRO: Ah, isso. A gente compra algumas peças da concessionária da região. Eu falei que era bom ver o preço da peça direto. Mas eles não têm sistema aberto, mandam uma tabela em PDF todo mês. Não precisa integrar, só quero cadastrar o preço da peça na mão.

CAMILA: Então o preço das peças é cadastrado pela equipe, sem integração.

LEANDRO: Isso. E aplicativo nas lojas também não, esse eu falei por falar. O link resolve.

Me: Certo, o que o resumo diz sobre aplicativo nas lojas não procede, então. Outra coisa: o cliente informa a placa, e vocês queriam puxar modelo e ano automaticamente?

PATRÍCIA: Se desse, seria legal. Mas se for caro ou complicado, a recepção preenche na mão. É só modelo, ano e cor.

Me: Anotado como desejo, não como obrigação.

LEANDRO: Isso.

CAMILA: Sobre prazos. Tem algum evento ou data que pesa?

LEANDRO: A gente quer abrir o sábado inteiro em Águas Claras em março. Seria ótimo ter pelo menos o essencial rodando antes disso, mas não é uma obrigação, ninguém perde dinheiro se atrasar uma ou duas semanas.

PATRÍCIA: E queria testar com a equipe uns quinze dias antes de abrir para o cliente.

Me: Entendi, janela de teste interno. E depois que entregar, o que vocês esperam de suporte?

LEANDRO: Que a gente consiga falar com alguém nos primeiros meses se tiver dúvida ou erro. Nada de plantão de madrugada, é oficina, horário comercial.

Me: Ótimo, isso cabe na garantia. Última pergunta de contexto: vocês têm um manual de marca, cores, logo?

PATRÍCIA: Temos, é um PDF. A cor é um azul bem escuro com laranja, o Leandro que sabe os códigos. Mando depois junto com a planilha atual das ordens.

Me: Perfeito. Fechando o que entendi: um sistema web, sem aplicativo nas lojas, com link para o cliente aprovar orçamento por item, ver fotos e acompanhar o carro; agendamento pelo cliente com limite por unidade; recepção por unidade; mecânico no tablet com diagnóstico, fotos e peças; aviso automático quando fica pronto; pagamento pelo link; painel e relatório por unidade; estoque na segunda fase; nota fiscal e integração com a concessionária ficam de fora. Faltou alguma coisa?

LEANDRO: Acho que não. Só reforçando que o cliente aprovar item por item é o mais importante para mim.

PATRÍCIA: E o histórico do carro, para o cliente voltar sempre.

Me: Combinado. A Fluxo envia a proposta com prazo e valor, e vocês mandam o manual de marca e a planilha atual. Obrigado, gente.

LEANDRO: Obrigado a vocês. Fico aguardando.
