# Entrada (JSON) e saídas

O modelo lê a transcrição e escreve o JSON; o script calcula e escreve os três arquivos (quatro na rota Sistema). Modelo completo: `exemplos/horizonte-ficticio.json`.

## Campos do JSON
| Campo | O que é | Obrigatório |
|---|---|---|
| `projeto`, `cliente`, `reunioes` (`[{call, data}]`) | identificação | projeto e cliente |
| `contexto` (`resumo`, `pessoas: [{nome, papel}]`) | quem é o cliente e quem participa | recomendado |
| `falas` (`[{texto, quem, momento}]`) | 2 a 4 falas literais | recomendado |
| `problem_statement` (`statement` + `quem_sofre`, `o_que_acontece_e_onde`, `quanto_custa_hoje`, `como_saber_que_resolveu`, cada um `{texto, status, origem}`) | as 4 perguntas | sim |
| `causas` (`[{causa, evidencia, origem, categoria_6m}]`) | vira o diagrama de causas da proposta | recomendado |
| `fluxo_atual` (`[{etapa, quem, destaque, espera, o_que_acontece}]`) | vira o diagrama de fluxo da proposta | recomendado |
| `por_que_agora` (`{titulo, gancho, consequencia, fonte_externa}`) | gancho de prazo | não |
| `trilha`, `imersao`, `marcha` (`{valor, processo_padronizado, justificativa, citacao, status}`), `lentes_adicionais`, `dado_medido` | critérios | sim |
| `fluxos` e `fluxos_opcionais` (`[{nome, complexidade, justificativa ou motivo}]`); complexidade: `levantamento`, `baixa`, `media` ou `alta` | escopo e opcionais | fluxos sim |
| `consultores` (`{valor, justificativa}`) | executores; se ausente, a skill infere | não |
| `frentes` (`{valor, justificativa}`) | consultores mapeando fluxos diferentes ao mesmo tempo; padrão 1 (um único comitê valida) | não |
| `ritmo` (`{mapeamento, decisao, ponto_focal_dedicado}`) | reuniões por semana; padrão 2 no mapeamento, 1 nas decisões, 1,5 com ponto focal dedicado | não |
| `sistema` (`{integracoes, jornadas, usuarios, restricoes}`) | só na rota Sistema: vira o `Briefing para a CCE` | rota Sistema |
| `cce_dimensionamento` (`{semanas: {otimista, provavel, conservador}, preco_provisorio, origem}`) | devolvido pela skill `dimensionamento-cce`; sem ele a proposta da rota Sistema fica PENDENTE | rota Sistema |
| `resolucao` (`{meses, extensao_meses, justificativa}`) | padrão 3 + 3 opcionais | não |
| `artefato_de_uso`, `ferramentas` (até 3) | entrega da Construção e métodos da trilha | sim |
| `entregaveis` (`[{fase, entregavel, criterio_de_aceite, artefato_de_uso}]`) | **critério com número, % ou prazo** | sim |
| `indicadores` (`[{indicador, valor_de_partida, meta, como_medir, quem_mede}]`) | Retorno de 60 dias | sim |
| `gestao_da_mudanca` (5 `{passo, quando, o_que_fazemos}`) | nos 5 passos, na ordem | sim |
| `fora_do_escopo` (`[{item, motivo}]`), `premissas`, `riscos`, `perguntas` (`[{assunto, o_que_nao_ficou_claro, pergunta, o_que_assumimos}]`), `pontos_abertos` | | recomendado |
| `faixa_citada`, `decisao_comercial` | faixa de preço citada na reunião; decisão do consultor | não |
| `parametros` | `valor_consultor_semana` (usado só pela skill `precificacao-pro`) | não |
| `fluxos[].fatores` (`{atividades, sistemas, passagens, dado}`) | pontuação da régua 3.1; `dado` = disponivel, parcial ou inexistente. Sem fatores, usar `complexidade` direto (baixa, media, alta) com aviso. `tipo: "levantamento"` para fluxo só de levantamento | recomendado |
| `fluxos[].inicio`, `fim`, `dono`, `areas`, `sistemas`, `dado_faltante`, `sipoc` (`{fornecedores, entradas, caixas[5 a 8], saidas, clientes}`) | SIPOC e fluxo macro para validar o recorte | recomendado |
| `risco_4a_marcha` (`{sim, motivo, status}`) | sim se o diagnóstico cita integração entre sistemas, migração de dados ou desenvolvimento | sim |
| `premissas_roi` (`[{premissa, valor, unidade?, fonte}]`) | os fatores do custo da dor nos termos do cliente (por exemplo, orçamentos por mês, conversão, ticket, margem; ou horas e custo da hora), com valor numérico; fonte = cliente disse, estimativa ou benchmark; sem fonte fica marcada. A `calculadora-roi-pro` parte daqui (`scripts/esqueleto_roi.py`) | sim |
| `campo_mapeamento_semanas`, `ferramentas_trilha_semanas` | campo do mapeamento (régua 4.1) e ferramentas da trilha fora do paralelo (régua 5) | não |
| `linguajar` (`[termos]`) | jargões e termos do cliente, tirados da transcrição, para todo material voltado a ele | recomendado |
| `transcricao_disponivel` (`false` se não houve transcrição) | alerta no documento, sem travar | não |
| `proposta` | textos da proposta (abaixo) | sim |

### `proposta`
`titulo_capa`, `subtitulo_capa` (não repete o título), `local`, `data`, `equipe`, `variacao` (A a D), `notas_capa`; `titulo_problem` e versões curtas das 4 respostas (`quem_sofre_curto`, `o_que_acontece_curto`, `como_saberemos_curto`, `impacto_curto`); `resumo` (`titulo`, `exploracao`, `construcao`, `resolucao`, `dor`, `resultado_esperado`); `fases` (`titulo` e o que o cliente recebe por fase); `diagrama_fluxo` (`titulo`, `desvio_de`, `desvio_no`, `desvio_texto`, `retorno_de`, `retorno_para`, `retorno_texto`); `diagrama_causas` (`titulo`, `sintoma`); títulos de ferramentas, cronograma, entregáveis, retorno, investimento e fora; `marcos` por fase; `escopo_opcoes` (até 4 itens por opção); `validade`; `proximos_passos` (`passos`, `precisamos`); `contato` (`nome`, `email`, `telefone`); `opcionais_prioridade` (ordem dos até 3 slides opcionais; padrão: causas, fluxo, ferramentas, por que agora).

## Regras de escrita (valem para todo texto que vai ao cliente)
- Até 2 linhas por texto de slide: as versões `_curto` existem para isso.
- Pessoas pelo nome; cargo só para grupo ("os sócios").
- Expressões completas: "pequenas e médias empresas"; "como saberemos que resolveu".
- Título com conclusão; subtítulo só como recorte para o cliente, nunca descrevendo o slide.
- Fonte no slide só para dado externo à conversa (CRM, pesquisa, base pública), em `fonte_externa`.
- Critério de aceite calculável: "usado em 80% dos pedidos novos na semana 2", não "aprovado pelos sócios".
- Nenhuma menção à origem da régua, a apresentações internas, a outros projetos ou a pessoas de fora da Fluxo.
