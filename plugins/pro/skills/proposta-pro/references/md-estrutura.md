# Contrato do md de estrutura

Formato lido por `scripts/validar_proposta.py` e `scripts/gerar_pptx.py`. Exemplo completo: `assets/exemplo-estrutura.md`.

- `## Seção` abre cada bloco. Linhas `- chave: valor` são campos; `- texto` são itens de lista; tabelas em pipe são linhas de dados.
- Valor `PENDENTE` marca campo sem resposta (aparece em destaque no slide).
- Cada seção de slide aceita `- titulo:` (frase com conclusão, mínimo 4 palavras; marque o trecho-chave com `**negrito**`), `- subtitulo:` (recorte para o cliente, nunca descrição do slide; opcional), `- fonte:` (rodapé do slide, **só para dado de fonte externa à conversa**: CRM, pesquisa, base pública; sem fonte, sem rodapé) e `- notas:` (notas do apresentador, em linguagem falada simples).
- Meta aceita `- notas:` (notas da capa). O subtítulo da capa não repete o título. Não existe mais rodapé geral de fontes.

| Seção | Campos | Obrigatória |
|---|---|---|
| Meta | cliente, projeto, data, equipe, variacao (A a D), trilha; recomendados: decisor (quem decide e participa da reunião), data_retorno (próxima reunião, vira nota do apresentador); opcionais: documento, subtitulo, local, foto_capa | Sim |
| Voz do cliente | itens `"fala" — nome, cargo` (3 a 5, literais) | Recomendada |
| Custo da dor | kv titulo, total_mes, total_ano, nada_12m; tabela linha, conta, valor_mes (até 5, vinda da calculadora de ROI); itens `opção \| ganho/mês \| payback` (até 3) | Recomendada |
| Problem Statement | statement, quem_sofre, o_que_acontece, impacto (**bloqueante**), como_saberemos, fala ("texto" — nome, cargo) | Sim |
| Resumo executivo | exploracao, construcao, resolucao, resultado_esperado, dor | Sim |
| Por que agora | gancho, consequencia | Não |
| Fases | tabela: fase, o_cliente_recebe | Sim (3 linhas) |
| Gestão da mudança | tabela: passo, quando, o_que_fazemos (5 linhas, na ordem: entender por que mudar, querer mudar, saber como, conseguir fazer, manter); kv opcional titulo_faixa | Sim (aviso se faltar) |
| Ferramentas da trilha | tabela: ferramenta, o_que_faz (máx. 3) | Não |
| Cronograma | tabela: fase, inicio, fim (semanas), reunioes, marcos | Sim (3 linhas) |
| Entregáveis | tabela: fase, entregavel, criterio_de_aceite (indicador com meta calculável: número, % ou prazo), artefato_de_uso (sim ou não) | Sim |
| Retorno de 60 dias | indicador, como_medir, quem_mede, meta, valor_de_partida | Sim |
| Case | cliente, problema, feito, mudou | Não |
| Investimento | tabela: opcao (Exploração, Construção, Resolução, nessa ordem), inclui, escopo (itens separados por `;`, até 4), prazo, valor, parcelas (percentuais por marco, vindos do dimensionamento, ex.: 64/36), recomendada; opcional mensalidade; kv opcional rotulo_recomendada, validade; itens `OPCIONAL | nome | + semanas | + valor` para fluxos despriorizados | Sim (3 linhas) |
| Fora do escopo | itens de lista | Sim |
| Premissas | itens de lista | Recomendada |
| Próximos passos | decisao, validade; tabela quando, passo, detalhe (até 4); itens `PRECISAMOS | texto` (até 4) e `CONTATO | nome | e-mail | telefone` (até 2) | Sim |
| Perguntas abertas | itens de lista | Não |

Pendência conhecida: os sete campos do Problem Statement devem ser alinhados com a ficha do diagnóstico; por ora o contrato usa quatro obrigatórios.


## Diagramas (opcionais, entram no teto de 3 opcionais)
Seções `## Diagrama 1`, `## Diagrama 2` com `- tipo:` e `- titulo:`. Tipos:
- `fluxo`: tabela `no | area | destaque (sim/não)`; kv `retorno_de`, `retorno_para`, `retorno_texto` (seta de volta), `desvio_de`, `desvio_no`, `desvio_texto` (desvio tracejado laranja), `nota`.
- `antes_depois`: tabela `nome | itens` (itens separados por `;`, até 3 origens); kv `rotulo_antes`, `rotulo_depois`, `depois_nome`, `depois_texto`, `depois_nota`, `rodape`.
- `barras`: tabela `rotulo | valor | texto | fora (sim/não)` (barra hachurada = fora do escopo); kv `total`, `nota`, `rotulo_lista`; itens `Fica fora | por quê`.
- `blocos`: tabela `bloco | nivel (alta/media/baixa) | destaque`; kv `nota_titulo`, `nota_texto`, `legenda`.
- `caminho`: tabela `pessoa | area | etapa`; kv `chegada`, `chegada_texto`, `resumo`, `nota`.
- `organograma`: kv `topo_rotulo`, `topo`, `lateral_rotulo`, `lateral`, `lateral_detalhe`, `direita_rotulo`, `direita`, `numero`, `numero_texto`; tabela `nome | detalhe` (até 4).
- `etapas`: tabela `etapa | descricao | reunioes`; itens `Validação | nº da etapa` (losango).
- `causas`: kv `sintoma` (e opcional `rotulo_sintoma`); tabela `causa | evidencia` (até 6; evidência com fala ou dado do cliente). Bom para a variação A.
Textos de caixas nunca estouram: o gerador reduz a fonte e o QA acusa o que não cabe.

## Campos novos de outras seções
- Fora do escopo: itens `Título | explicação` (explicação opcional); Premissas: itens numerados (i), (ii)… no painel escuro.
- Retorno de 60 dias: tabela `indicador | valor_de_partida | meta | como_medir | quem_mede` (até 3 linhas) e kv opcional `retorno_texto`.
- Investimento: kv opcional `validade`. Próximos passos: ver a tabela acima; sem itens PRECISAMOS, o painel mostra a `decisao`.
- Entregáveis: coluna opcional `o_que_recebe`.
