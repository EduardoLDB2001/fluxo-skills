# Problem Statement: as quatro perguntas

O dimensionamento gera um **rascunho** do Problem Statement logo depois do diagnóstico, preenchido com o que a reunião trouxe, para ser validado com o cliente no aprofundamento. A Construção começa por ele. São o insumo mais valioso da skill: decidem a proposta e a calculadora de ROI.

| Pergunta | Chave no JSON | Exemplo de boa resposta | Se estiver em aberto |
|---|---|---|---|
| Quem sofre com o problema | `quem_sofre` | "Comercial (perde o pedido) e os 3 orçamentistas" | Perguntar quem opera e quem decide; o mapa macro mostra o fluxo com as áreas |
| O que acontece e onde | `o_que_acontece_e_onde` | "Orçamento leva 6 dias úteis; para 2 dias esperando o cliente completar o desenho" | Pergunta para o aprofundamento, com o fluxo macro e as esperas |
| Quanto custa hoje | `quanto_custa_hoje` | "≈ R$ 82 mil de margem por mês: 9 pedidos × R$ 38 mil × 24%" (conta aberta) | **A proposta não sai.** A calculadora de ROI abre o aprofundamento para fechar o custo da dor com as premissas editáveis |
| Como vamos saber que resolveu | `como_saber_que_resolveu` | "Tempo de resposta do orçamento em dias úteis, medido igual no início e 60 dias depois" | Pergunta para o aprofundamento: indicador, linha de base e meta |

Cada resposta leva `status`: `confirmado` (dito pelo cliente), `declarado` (número do cliente, não verificado), `inferido` (conta ou conclusão nossa) ou `aberto`. Resposta vazia é tratada como `aberto`.

Regras:
- **Custo da dor sempre com a conta aberta** (volume × frequência × valor = custo), com a origem de cada número. Sem número, descrever o risco: o que acontece se nada mudar.
- Não promover `inferido` a `confirmado` sem o cliente dizer.
- Pergunta em aberto vira pergunta ao consultor, em linguagem de conversa, com o que assumimos por enquanto.
