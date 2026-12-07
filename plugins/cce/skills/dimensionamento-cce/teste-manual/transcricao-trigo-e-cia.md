# Fluxo <> Trigo & Cia: diagnóstico (TRANSCRIÇÃO FICTÍCIA PARA TESTE)

> Material inventado para testar a skill dimensionamento-cce. Empresa, pessoas e números são fictícios.

## Resumo

**Data:** 25/11/2026
**Participantes:** Marina Souza (Fluxo), Rafael Lima (Fluxo), Helena Prado (Trigo & Cia), Carlos Prado (Trigo & Cia)

### Contexto da Reunião
A Trigo & Cia é uma padaria com duas lojas em Brasília. Hoje as encomendas de bolos e salgados chegam por WhatsApp e por um caderno, e alguns pedidos se perdem. A Fluxo conversou sobre um aplicativo de encomendas.

### Pontos Principais
- Aplicativo para clientes encomendarem bolos e salgados, com pagamento do sinal por Pix.
- Painel para atendimento e para a cozinha.
- Integração com emissão de nota fiscal eletrônica.
- Aviso por WhatsApp quando a encomenda ficar pronta.
- Aplicativo publicado para iOS e Android nas lojas.

### Próximos Passos
- Fluxo envia uma proposta com prazo e valor.
- Helena envia as fotos e a lista de produtos.

---

## Tudo

Meeting Title: Fluxo <> Trigo & Cia: diagnóstico
Date: 2026-11-25
Meeting participants: Marina Souza, Rafael Lima, Helena Prado, Carlos Prado

Transcript:

Me: Bom dia, gente. Tudo bem? Obrigada por reservar esse horário.

HELENA: Bom dia! Tudo bem sim, e vocês? Desculpa, o Carlos já entra, ele está estacionando.

Me: Tranquilo. Enquanto isso, eu me apresento rápido: eu sou a Marina, aqui do projeto de software da Fluxo, e esse é o Rafael, que vai me ajudar a entender o que vocês precisam. Hoje é uma conversa de entendimento, a gente ainda não fecha nada. Depois eu volto com uma proposta.

RAFAEL: Oi, Helena. Prazer. A ideia é você contar como funciona hoje e o que está doendo, que a gente vai fazendo perguntas.

HELENA: Perfeito. Então, a gente tem duas padarias aqui em Brasília, a da Asa Sul e a do Lago Norte. A parte de encomenda de bolo, de salgado para festa, é a que mais dá trabalho.

CARLOS: Cheguei, desculpem. Bom dia a todos.

Me: Bom dia, Carlos. A Helena estava começando a contar das encomendas.

HELENA: Isso. Hoje o cliente manda mensagem no WhatsApp da loja, a atendente anota num caderno, às vezes numa folha solta, e depois passa para a cozinha. Já aconteceu de perder pedido, de a cozinha fazer o bolo errado, de a pessoa chegar e o bolo não estar pronto.

CARLOS: No mês passado perdemos duas encomendas de aniversário. Foi um desastre. A pessoa já tinha até pago o sinal por Pix e a gente não achou o pedido.

RAFAEL: Quantas encomendas vocês recebem, mais ou menos, por semana?

HELENA: Umas trinta, quarenta por semana nas duas lojas juntas. Em época de festa, tipo Natal e Páscoa, passa de cem.

Me: E o que vocês imaginam como solução? Pode ser bem livre.

HELENA: A gente queria um aplicativo onde o cliente escolhe o bolo, o tamanho, o sabor, o recheio, a data e a loja para retirar, e paga o sinal na hora. Aí o pedido já cai organizado para a atendente e para a cozinha.

RAFAEL: Quando você fala do sinal, é um percentual do valor?

HELENA: Cinquenta por cento. O resto paga na retirada, no balcão, como já é hoje. O sinal tem que ser por Pix.

CARLOS: Só Pix. Cartão a gente nem quer pelo aplicativo por enquanto, por causa da taxa.

Me: Entendi, então o pagamento dentro do app é só o sinal em Pix. E o restante continua presencial.

HELENA: Isso.

Me: Hoje vocês têm alguma conta ou gateway de pagamento? Alguma plataforma que gera o Pix com confirmação automática?

CARLOS: Hoje a gente recebe Pix direto na conta do banco, com a chave. Mas o contador me falou que tem uns serviços com API que confirmam o pagamento sozinhos, tipo Mercado Pago, Asaas. Não escolhemos nenhum ainda.

RAFAEL: Então a escolha do serviço ainda está em aberto.

CARLOS: Está. Eu confio no que vocês indicarem, desde que a taxa seja baixa.

Me: Certo. Vamos falar de quem usa. Quem seriam as pessoas que mexem no sistema?

HELENA: O cliente, no celular. A atendente, que confirma e acompanha os pedidos. A cozinha, que precisa ver o que produzir cada dia. E eu e o Carlos, que queremos ver quanto entrou, quantas encomendas por loja.

RAFAEL: A atendente fica em cada loja?

HELENA: Fica. Uma na Asa Sul, outra no Lago Norte, às vezes duas. E a cozinha é uma só, é central, fica na Asa Sul e abastece as duas lojas.

Me: Então a atendente de cada loja só deveria ver os pedidos da própria loja?

HELENA: Isso, só da loja dela. A cozinha vê tudo, das duas. E eu e o Carlos vemos tudo também.

RAFAEL: E o cliente? Ele vê só os pedidos dele, imagino.

HELENA: Só os dele. E ele precisa se cadastrar, né? Para a gente ter o telefone.

Me: Cadastro com e-mail e senha? Ou telefone?

HELENA: Acho que telefone é mais fácil. Mas eu não sei como funciona, pode ser o que vocês acharem melhor.

Me: A gente define isso depois, ok. Vou anotar como uma dúvida de login. Agora, o cardápio. Quantos produtos mais ou menos?

HELENA: Uns quarenta bolos entre sabores e tamanhos, e uns vinte tipos de salgado, que são vendidos por cento. Cada produto tem foto, nome, descrição e preço.

RAFAEL: Quem cadastra e altera esses produtos e preços?

HELENA: Eu. Eu quero poder mudar preço e tirar um produto do ar quando acaba um ingrediente. Pelo celular ou pelo computador, tanto faz.

CARLOS: O preço é o mesmo nas duas lojas.

RAFAEL: E o cliente escolhe bolo com recheio. É uma lista fixa de recheios?

HELENA: É. Cada bolo tem uma lista de recheios possíveis, e alguns têm acréscimo de preço. Tipo, recheio de nozes é mais caro.

Me: E tem personalização? Escrever um nome no bolo, tema da festa?

HELENA: Tem, o cliente digita uma frase para escrever no bolo e pode mandar uma foto de referência do tema. A decoração é combinada depois pelo WhatsApp com a atendente, porque varia muito.

RAFAEL: Então o app não precisa fechar o preço da decoração.

HELENA: Não, esse ajuste a atendente faz depois. O app registra o pedido básico e o sinal.

Me: E a data? O cliente escolhe qualquer data?

HELENA: Não, tem que ter pelo menos dois dias de antecedência, e a gente limita a quantidade de encomendas por dia, porque a cozinha tem capacidade. Hoje o limite é vinte encomendas por dia para as duas lojas.

RAFAEL: Esse limite muda?

HELENA: Muda em época de festa. Quero poder alterar sozinha.

Me: Certo. E depois que o pedido é feito, qual é o caminho? Quem confirma?

HELENA: A atendente olha, confere se está tudo certo e confirma. Se tem alguma dúvida, ela chama o cliente no WhatsApp. Aí o pedido vai para a cozinha com a data.

RAFAEL: E a cozinha, o que ela precisa ver?

HELENA: Uma tela com a lista do dia e dos próximos dias: o que fazer, quantidade, recheio, frase, foto de referência. E ela marca quando começou e quando ficou pronto.

CARLOS: A cozinha hoje imprime um papel. A gente poderia imprimir uma comanda para colar na caixa.

HELENA: Ah, mas a equipe da cozinha prefere ver numa tela grande, na parede. Tem um monitor lá. Imprimir não precisa.

RAFAEL: Então só tela. Sem impressora.

HELENA: Isso.

Me: Quando ficar pronto, vocês falaram de avisar o cliente.

HELENA: Sim. Que chegue uma mensagem no WhatsApp do cliente: "seu bolo está pronto, pode retirar na loja tal". Hoje a atendente manda na mão.

RAFAEL: Um aviso no celular dentro do aplicativo, uma notificação, serviria?

HELENA: Eu prefiro WhatsApp, o cliente vê na hora. Notificação do app ele pode nem abrir.

Me: Certo. O WhatsApp automático exige uma conta empresarial com a API oficial. Vocês têm?

HELENA: Temos o WhatsApp Business no celular da loja, mas não sei se é essa API.

Me: Provavelmente não é. Eu anoto como ponto de atenção, a gente confirma o que precisa para enviar mensagem automática.

CARLOS: Se for complicado, no começo pode ser só a notificação do app e a atendente manda o WhatsApp.

Me: Boa. Aí a gente decide isso quando for montar a proposta.

RAFAEL: Sobre o aplicativo em si. O cliente baixa na loja de aplicativos?

HELENA: Eu achei que sim. A maioria dos clientes usa iPhone, mas muita gente tem Android também.

CARLOS: Mas se for um link que abre no celular, sem baixar, para mim está ótimo também. O importante é o cliente conseguir pedir fácil.

Me: Então vocês não exigem estar na plei store e na App Store.

CARLOS: Não exijo. Se der para ter um link no Instagram e no QR code da loja, já resolve.

RAFAEL: Anotado. Isso ainda precisa ser decidido, mas não é uma exigência.

Me: E sobre a nota fiscal? O resumo da conversa que você me mandou antes citava isso.

HELENA: Não, a nota fiscal quem emite é a contadora, por fora, depois que o cliente retira. Não precisa integrar nada no aplicativo. Era só para vocês saberem.

RAFAEL: Beleza, então fora do escopo.

Me: Vocês têm alguma referência de aplicativo que gostam? Algum parecido?

HELENA: Gosto do app de uma rede de cafés que o cliente escolhe o produto e retira. E do iFood no jeito de acompanhar o pedido.

CARLOS: Só no jeito do acompanhamento: recebido, confirmado, em preparo, pronto. Não quero nada de entrega, a gente não entrega.

Me: Então o cliente acompanha o status do pedido dentro do app, com esses quatro estágios.

HELENA: Isso. Recebido, confirmado, em preparo, pronto. E retirado no final.

RAFAEL: Vocês falaram de relatórios para você e o Carlos. O que querem ver?

HELENA: Bem simples. Quanto entrou de sinal no mês, quantas encomendas por loja, e quais os produtos mais pedidos. Não precisa de gráfico elaborado, uma tabela já serve.

CARLOS: E poder baixar em planilha, que a contadora usa.

Me: Alguma coisa de cupom de desconto, fidelidade?

HELENA: Ah, isso seria legal um dia. Um cupom para aniversariante. Mas eu não sei direito como funcionaria, deixa para depois.

CARLOS: Isso fica para uma segunda fase, se der certo.

Me: Perfeito, fica fora do começo. E de sistemas que vocês já usam? Estoque, caixa?

CARLOS: Usamos um sistema de caixa e estoque antigo, na loja. Um dia seria bom integrar o estoque para o aplicativo saber o que tem de ingrediente. Mas é um sistema velho, não sei nem se tem como.

RAFAEL: Isso vocês querem agora ou depois?

CARLOS: Depois, bem depois. Agora a prioridade é parar de perder encomenda.

Me: Certo, então o sistema de caixa e estoque fica de fora por enquanto, e a gente confirma depois se ele tem alguma forma de integrar.

RAFAEL: Sobre prazo, vocês têm alguma data em mente?

HELENA: A gente queria estar no ar antes da Páscoa, para pegar a temporada. Páscoa é em abril, né? Então até meados de março ficaria ótimo, mas não é uma data que, se passar, a gente cancela. Só melhor se der.

CARLOS: Não tem multa nem contrato com ninguém dependendo disso. É só para aproveitar a época.

RAFAEL: E orçamento? Dá para falar em faixa?

CARLOS: Prefiro ver a proposta primeiro. Mas não é um projeto de centenas de milhares, a gente é padaria.

Me: Tranquilo. Mais uma pergunta que a gente faz sempre: depois que o aplicativo estiver no ar, vocês esperam suporte? Se der problema, quem resolve?

HELENA: Eu esperava que vocês ajudassem se desse algum erro nos primeiros meses. Não precisa de plantão de madrugada, nem nada. É padaria, não é banco.

CARLOS: Se ficar fora do ar no sábado de manhã eu ia ficar bravo, mas dá para mandar mensagem e alguém resolver na segunda mesmo.

Me: Combinado. A gente tem um período de garantia depois da entrega para corrigir erros, e se vocês quiserem suporte contínuo isso é tratado como um serviço à parte.

HELENA: Ótimo. Eu só preciso saber o quanto vai custar isso.

Me: Claro. Para finalizar: tem alguma coisa que vocês acham que a gente não perguntou e é importante?

HELENA: Acho que as fotos. Eu tenho fotos boas dos bolos mais vendidos, mas não de todos. Os que faltarem a gente tira.

CARLOS: Eu só queria reforçar: a coisa mais importante é a atendente e a cozinha enxergarem o mesmo pedido. O resto é bônus.

Me: Isso ficou bem claro. Vou organizar tudo, mandar uma proposta e a gente marca a segunda conversa para validar. Muito obrigada pelo tempo de vocês.

HELENA: Obrigada, Marina! Qualquer coisa a gente se fala.

CARLOS: Obrigado a todos. Bom trabalho.

RAFAEL: Valeu, pessoal. Até a próxima.
