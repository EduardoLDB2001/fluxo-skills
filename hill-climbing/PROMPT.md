# Prompt para o Claude Code: hill climbing das skills de CCE

Cole tudo abaixo do traço no Claude Code, aberto na raiz do repositório `fluxo-skills`.

---

Você vai montar e rodar um ciclo de hill climbing sobre as três skills deste repositório (`plugins/cce/skills/dimensionamento-cce`, `preparar-diagnostico`, `revisar-diagnostico`) e criar um dashboard para eu acompanhar a evolução de cada indicador. Responda em português, direto e técnico. Leia primeiro `hill-climbing/PLANO.md`: ele define o ciclo, as regras, os portões, os pesos e todos os indicadores (ids PRE, DIM, PROTO, PROP, PRC, REV, EFI). Este prompt diz como executar. Se algo do plano e deste prompt divergir, vale o plano; avise a divergência.

## Fase 0: leitura e preparação (não altere nenhuma skill ainda)

1. Leia `README.md`, os `SKILL.md` das três skills, `dimensionamento-cce/contrato-md.md`, `terminologia.md`, `CHANGELOG.md` e os scripts de teste (`testar_exemplos.py`, `testar_bordas.py`, `revisar-diagnostico/scripts/testar.py`, `preparar-diagnostico/scripts/validar_pre.py`).
2. Crie a branch `hill/AAAAMMDD` (data de hoje). Todo o trabalho acontece nela. Nada de push sem eu pedir.
3. Confirme que os testes atuais passam e rode `higiene.py --raiz .`. Se algo falhar já no início, pare e me diga.

## Fase 1: harness de medição (pasta `hill-climbing/`, fora das skills)

Crie, sem tocar nas skills:

- `casos/`: casos de ouro, divididos em `treino/` e `reserva/` (70% e 30%, sorteio com semente fixa registrada em `casos/SEMENTE.txt`). Parta dos exemplos fictícios e de teste que já existem no repositório (`exemplos/`, `teste-manual/`) e **crie casos novos fictícios** para cobrir: projeto parado, rejeitado, inovação sem demanda validada (rota C), lacuna técnica pontual (rota B), vermelho em Decisão, vermelho em Investimento, dois vermelhos, ficha cheia, ficha vazia, cliente sem porte informado e cliente de cada porte. Cada caso tem um arquivo `esperado.json` com os resultados corretos **calculados à mão a partir do playbook e do plano, não da saída atual da skill** (anote em `esperado.json` a origem de cada valor). Para o semáforo, monte uma tabela de verdade com cerca de 30 combinações.
- `casos/transcricoes/`: pelo menos 6 transcrições **fictícias** curtas, rotuladas com os alertas que `sinais.py` deveria disparar, para medir REV-1. Para preparar-diagnóstico, 4 leads fictícios (nome, ramo, site fictício) com um arquivo de pré-diagnóstico esperado em estrutura (não em texto).
- `medir.py`: um comando `python3 -I hill-climbing/medir.py --grupo treino|reserva|ambos --saida hill-climbing/rodadas/<id>.json`. Ele roda cada etapa e calcula **todos** os indicadores do plano, cada um com: `id`, `valor` (0 a 100, quando fizer sentido), `bruto` (número original, com unidade), `meta`, `minimo`, `status` (ok, abaixo_da_meta, abaixo_do_minimo, aberto), `detalhe` (o que falhou, com caso e item). Indicadores sem dados ficam `aberto` e **não entram na nota** (DIM-2). Os checklists viram listas de itens `{id, texto, passou, evidencia}`.
- Portões: testes, higiene, versão sincronizada, determinismo (rode a geração duas vezes e compare o hash), contrato do markdown, ausência de nomes de equipe e da cifra proibida nos materiais. Qualquer portão vermelho zera a decisão de aceitar, mas a medição continua e é registrada.
- Nota: média ponderada conforme o plano; calcule separado para treino e reserva; calcule também por etapa.
- Tempo e custo: meça segundos de cada script (mediana de 3 execuções e p95). Para a execução completa pela skill (EFI-2 a EFI-6), rode cada caso de ouro pelo `claude -p "<pedido>" --output-format json` com a skill instalada em um diretório temporário isolado, e leia `duration_ms`, `total_cost_usd`, `num_turns` e `usage` do JSON de saída, se existirem na sua versão; se algum campo não existir, registre `aberto` e diga qual. Limite de segurança: no máximo 3 execuções completas por caso e por iteração, e pare tudo se o custo acumulado do ciclo passar do orçamento que eu informar em `hill-climbing/orcamento.json` (crie com `{"custo_max_usd_ciclo": null}` e **me pergunte** o valor antes de gastar com execuções completas; sem valor, rode só os indicadores por script).
- Itens de leitura qualitativa de PRE e REV: implemente o juiz por modelo (`claude -p`, contexto novo a cada item, resposta só `sim` ou `nao` com uma frase de evidência, três repetições, mediana). Marque no dashboard que esses itens são ruidosos. Se eu não aprovar o juiz, deixe-os como checklist manual `aberto`.
- `rodadas/`: um JSON por medição. `historico.jsonl`: uma linha por iteração (`n`, `data`, `sha`, `hipotese`, `indicadores_alvo`, `nota_treino`, `nota_reserva`, `por_etapa`, `portoes`, `tempo`, `custo`, `decisao`, `motivo`).
- `README.md` da pasta com os comandos e a explicação dos arquivos.

Regras do harness: os casos de ouro e o `medir.py` são **somente leitura** durante os ciclos (marque com um hash em `hill-climbing/TRAVA.sha256` e verifique a cada iteração; se mudarem, aborte e me avise). Nenhum caso de ouro usa dado de cliente real nem trecho das referências confidenciais.

## Fase 2: dashboard

Crie `hill-climbing/dashboard.py`, que lê `historico.jsonl` e `rodadas/` e gera **um único** `hill-climbing/dashboard.html`, estático, sem rede e sem biblioteca externa (SVG e JS inline; funciona abrindo o arquivo). Conteúdo:

1. **Topo:** nota geral por iteração (linhas separadas para treino e reserva), badge de cada portão (verde ou vermelho), última decisão (aceita ou rejeitada, hipótese e sha), nota atual contra o baseline.
2. **Um painel por etapa** (PRE, DIM, PROTO, PROP, PRC, REV, EFI): para cada indicador, o valor atual, meta, mínimo, mini-gráfico da evolução por iteração, e marcação de cada ponto como aceita ou rejeitada. Cor por status (ok, abaixo da meta, abaixo do mínimo, aberto) **e também ícone ou texto**, para não depender só da cor. Clicar no ponto mostra sha, hipótese e detalhe do que falhou.
3. **Tempo e custo:** gráfico por etapa e por iteração, com a linha do orçamento, e o custo em reais com a cotação registrada na rodada (se não houver cotação, mostrar em dólar).
4. **Checklists:** tabela do estado da última rodada, com filtro por etapa e por passou ou falhou, mostrando a evidência.
5. **Pendências para mim:** pedidos de aprovação (mudar caso de ouro, indicador `aberto`, decisão do juiz por modelo, orçamento de custo).
6. Acessível e legível em tema claro e escuro; paleta com contraste suficiente; legenda direta nos gráficos; tabela alternativa para cada gráfico.

Regenere o dashboard ao fim de toda iteração. Ao terminar a fase, abra o arquivo e confira se renderiza com os dados do baseline (use um navegador headless se tiver; se não tiver, valide o HTML e diga que não conseguiu olhar).

## Fase 3: baseline

Rode `medir.py --grupo ambos`, grave a rodada `000-baseline`, regenere o dashboard e **pare para me mostrar**: nota geral, nota por etapa, indicadores abaixo do mínimo, indicadores `aberto` e as perguntas pendentes (orçamento, juiz por modelo, pares reais de estimativa × real). Só continue depois da minha resposta.

## Fase 4: ciclo de melhoria

Depois do meu OK, repita até um dos critérios de parada do plano:

1. Escolha o indicador abaixo do mínimo ou da meta com maior ganho possível na nota. Escreva a hipótese em uma linha: o que muda, qual indicador deve subir, por quê.
2. Faça **uma** mudança pequena, só dentro das skills (markdown, script ou JSON delas). Nunca mexa no harness, nos casos de ouro, nos pesos ou nos orçamentos. Nunca copie texto das referências confidenciais. Mantenha a terminologia de CCE e Fluxo, e o que está nas regras do `SKILL.md` (por exemplo, o status só piora, nenhum campo tem padrão).
3. Se a mudança alterar comportamento das skills, atualize `VERSION`, a linha "Versão desta skill" do `SKILL.md`, o `plugin.json` (formato `AAAA.MMDD.n`) e o `CHANGELOG.md`, sem citar nomes de origem.
4. Rode `medir.py --grupo treino`. Decida com a regra do plano: aceita se todos os portões passam, a nota de treino sobe pelo menos 0,5 e nenhum indicador cai mais que 2 pontos. Se aceita, rode também `--grupo reserva`: se a nota da reserva cair mais de 1 ponto, **rejeite** por suspeita de ajuste fino demais. Aceita: faça commit na branch (mensagem com a hipótese e os indicadores; sem push). Rejeitada: `git reset --hard` para o commit anterior e registre o motivo.
5. Grave a linha no `historico.jsonl`, regenere o dashboard e escreva duas linhas de resumo no chat.
6. A cada 5 iterações, pare e me mostre o dashboard, as mudanças aceitas e o que ficou aberto.

Se você achar que um caso de ouro está errado, **não corrija**: registre em "Pendências para mim" com a justificativa e continue com os outros.

## Resposta final de cada sessão

Diga: nota inicial e final (treino e reserva), mudanças aceitas e rejeitadas, onde está o dashboard, o que **eu preciso testar ou validar** (abrir o dashboard, conferir 3 indicadores à mão, revisar os casos de ouro novos, responder as perguntas pendentes), e o que não foi possível acessar ou medir.
