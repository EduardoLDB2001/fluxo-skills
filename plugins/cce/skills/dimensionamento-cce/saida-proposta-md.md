# Saída: o markdown do dimensionamento

O entregável é um **markdown** (`[Dimensionamento CCE] {projeto}.md`), gerado por `scripts/gerar_md.py` a partir de um JSON. Ele alimenta a skill de proposta (slides) e o protótipo. Texto mais longo que o de uma proposta final, de propósito: o revisor de CCE precisa entender o contexto do projeto sem outro documento (reunião de 01/12/2026).

## O que o script decide (o modelo não escreve)

| Item | Como sai |
|---|---|
| Faixa e venda | `calcular_faixa.py` sobre `dimensionamento.entrada` |
| Status | Calculado: parado (critério de parada no F0) > atenção (demanda pouco detalhada, menos de duas reuniões, lacuna que mexe na venda) > pronto. O JSON só pode **piorar** |
| Preço | Só se o status não for parado. Das **fases** (semanas centrais × valor da semana, R$ 2.300 na cheia e R$ 1.150 na tranquila, mais a margem do porte do cliente: pequeno 5 a 10%, médio 10 a 15%, grande até 20%), em `scripts/precificacao.json`. Sem tipo de sprint digitado |
| Arquivo | Nome seguro (barra e dois-pontos viram "-") |

## Chaves do JSON

Obrigatória: `dimensionamento.entrada` (o JSON da régua, com o bloco `f0`). O resto é opcional e a seção só aparece se houver conteúdo.

| Chave | Seção do markdown |
|---|---|
| `projeto`, `status` (opcional, só piora), `cabecalho` (`cliente_projeto`, `responsavel_comercial`, `data_envio`, `transcricoes`: lista de `{call, data}`) | Topo |
| `problema` (`dor`, `problemas`), `visao_geral` (`tipo`, `publico`, `proposta_valor`, `principios`) | 1 |
| `perfis.tabela` (`[perfil, o que faz, permissão]`) | 2 |

Os números das seções são sequenciais e calculados pelo script (seção sem conteúdo some e não deixa buraco).
| `dimensionamento.inventario` (`[jornada, quem, onde, regra, citação]`), `fluxo` | 3 |
| `regras`, `modulos_criticos`, `seguranca` (`[[rótulo, texto]]`) | 4 a 6 |
| `roadmap` (`[fase, entrega, natureza]`; só *Prioritário* entra na conta) | 7 |
| `stack.itens`, `cronograma.sprints` (`[sprint, entregas, depende de]`; precisa fechar a venda) | 8, 9 |
| `prototipo_briefing` (`branding`, `telas`) | 11 |
| `f0_citacoes` (opcional: citação por critério de rejeição) | documento de rejeição |
| `cases` (lista padrão que o gerente edita) | 12 |
| `pontos_abertos` (nunca vazio; item em texto, ou `{texto, muda_escopo, pergunta, provisorio}`) | Pontos em aberto. Item com `muda_escopo: true` vira linha na seção de perguntas automaticamente |
| `perfil_projeto` (`gestao_interna` ou `inovacao`; opcional) | Define se a decisão de avanço traz a sugestão de discovery com PRO (só `inovacao` sem demanda validada) |
| `qualificacao` (opcional; ver abaixo) | Ficha de qualificação com semáforo, decisão de avanço e rota |
| `cabecalho.porte_cliente` (`pequeno`, `medio`, `grande`) | Define a margem do preço; extrair da transcrição ou perguntar ao usuário; sem ele vale o médio e o markdown avisa que foi assumido |
| `checklist_tecnico` (opcional) | Por tema: `{status: confirmado\|citado\|aberto\|nao_se_aplica, nota, lacuna_pontual}`; sobrescreve o que o script deduz |
| `dimensionamento.lacunas` (`[assunto, o que não ficou claro, pergunta, o que assumimos por enquanto]`) | Perguntas para o cliente (via gerente) |
| `duvidas_revisor` (lista), `dimensionamento.atencao` | 15: mensagem para o revisor |
| `dimensionamento` (`criterios`, `suposicoes`, `fronteira`, `imersao`, `observacoes`, `cortes`, `precedente`) | Anexo |

`call` aceita "Diagnóstico" ou "Aprofundamento" (qualquer texto é aceito).

## Ficha de qualificação (`qualificacao`)

Só o que o **cliente disse**, com a origem. Campo sem fala do cliente fica vazio: vira "não discutido" e vira pergunta para a próxima reunião. Nunca inventar número de impacto.

```json
"qualificacao": {
  "problema": "uma frase com a dor, nas palavras do cliente",
  "falas": [{"quem": "Leandro", "tema": "dor", "origem": "diagnóstico · 02/12/2026", "fala": "trecho literal"}],
  "indicadores": [{"nome": "Carros por semana", "hoje": "40", "meta": "", "origem": "diagnóstico · 02/12/2026 · Patrícia"}],
  "impacto": {"descricao": "", "valor_mensal_reais": null, "origem": "", "premissas": ""},
  "prioridade": {"nivel": "alta|media|baixa", "evento_critico": "", "prazo_desejado": "", "origem": ""},
  "decisores": [{"nome_ou_cargo": "", "papel": "decisor|patrocinador|usuario|influenciador|a_confirmar", "origem": ""}],
  "orcamento": {"existe": "sim|nao|parcial|nao_dito", "faixa_declarada": "", "origem": ""},
  "demanda_validada": false
}
```

`tema` das falas: `dor`, `requisito`, `prioridade`, `impacto`, `decisao`. O script transforma isso em: situação de cada critério (claro, parcial ou não discutido), semáforo (verde, amarelo ou vermelho; "não discutido" é amarelo), pontas soltas, perguntas para a próxima conversa, decisão de avanço e rota A/B/C provisória. Campos opcionais que pintam vermelho só quando o cliente disse: `problema_nivel: so_curiosidade`, `impacto.irrelevante`, `decisores_desconhecidos`, `orcamento.existe: faixa_rejeitada`, `processo_definido: false`. `decisor_participa: true` e `orcamento.faixa_aceita` habilitam o verde em Decisão e Investimento. O semáforo nunca muda a faixa da régua nem o preço.

## Como preencher

- **Linguagem acessível.** Quem lê as seções 1 a 11, os pontos em aberto e as perguntas é assessor comercial, não programador. Escrever o que o sistema faz para a pessoa, não como é feito. Termo técnico só na *Mensagem para o revisor* e no *Anexo*; se for indispensável no corpo, explicar entre parênteses na primeira vez. Tabela de troca:

  | Evitar no corpo | Escrever |
  |---|---|
  | multitenancy / multiloja isolado | várias lojas no mesmo sistema, cada uma vendo só os seus dados |
  | RN específica / RN crítica | regra própria do negócio / regra que não pode errar (ex.: cálculo de valores) |
  | concorrência | duas pessoas mexendo no mesmo item ao mesmo tempo |
  | PWA | site que se instala no celular como app |
  | gateway de pagamento | serviço que processa o pagamento (Pix, cartão) |
  | webhook, API | aviso automático entre sistemas / conexão com outro sistema |
  | régua, F2, D3, teto | não aparecem no corpo; ficam no Anexo |
  | isolado / instâncias | explicar o efeito para o cliente, em uma frase |

  Dúvida de jargão: reescrever como o gerente explicaria ao cliente numa conversa.
- **Todo ponto em aberto que muda escopo, prazo ou preço vira pergunta ao cliente**, em linguagem de conversa (sem termo jurídico nem de contrato), com o que assumimos por enquanto. Usar `muda_escopo: true` e `pergunta` em `pontos_abertos`; o script copia para a seção de perguntas. No máximo 5 perguntas por rodada: se passar disso, priorizar as que mais mexem no prazo.
- **Fluxo principal completo:** toda etapa traz `dados` (o que é guardado ou pedido) e `validacoes`; vazio sai "a confirmar" com aviso no terminal.
- **Preço:** o script compara o resultado com o padrão de preços de CCE (R$ por dia útil e faixa de contratos) e avisa se está abaixo, dentro ou acima. A comparação vem de amostra pequena e é para o revisor, não para o cliente.
- **Sprint:** 1 semana ([declarado] 13/11; a planilha de precificação ainda usa 10 dias úteis, **[aberto]** alinhar com o Augusto). Mudar em `SEMANAS_POR_SPRINT` (`calcular_faixa.py`).
- **Grafia:** "de CCE", "em CCE", "por CCE" (CCE sem artigo).
- **Roadmap:** tudo que está na conta é *Prioritário*. *A confirmar* e *Futuro* nunca entram no cronograma.
- **Pontos em aberto:** lacunas, documentos que o cliente ainda precisa mandar e toda dependência externa.
- **Não inventar:** histórico, logs ou permissões que ninguém discutiu viram "não discutido nas reuniões".
- **Stack:** React, Nest e PostgreSQL (provisória, decisão de 08/12/2026), sempre premissa a validar com o tech lead de CCE.
- **Cases:** a skill traz a lista padrão e o gerente tira ou coloca (**[aberto]** onde vive a lista padrão).
