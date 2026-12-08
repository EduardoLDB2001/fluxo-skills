# Contrato do markdown de dimensionamento (v2)

O markdown `[Dimensionamento CCE] {projeto}.md` é a interface entre esta skill e quem vem depois dela: a skill de proposta, o protótipo, o roteiro do aprofundamento, os requisitos e a atualização pós-protótipo. Este arquivo diz o que quem consome pode contar que existe. Quem gera é `scripts/gerar_md.py`; quem confere é `scripts/validar_md.py`.

## Como reconhecer a versão

A última linha do arquivo traz a marca `<!-- contrato-md: v2 · skill 2026-12-08.1 -->`. **Sem a marca, o arquivo é de uma versão antiga**: ler com cuidado e, se possível, gerar de novo. Contrato diferente de v2: parar e conferir este arquivo antes de ler.

## Regras de quem consome

1. **Ler a seção pelo título, nunca pelo número.** Os números são calculados e a seção sem conteúdo some.
2. **Nunca refazer número.** Prazo, faixa, preço, semáforo e margem são copiados do arquivo; quem recalcula é `gerar_md.py`.
3. **Respeitar a origem.** Cada afirmação traz `(origem: …)`. O que não tem origem é suposição da skill e não vira fato na proposta.
4. **Falas do cliente são literais.** Podem ser citadas como estão, com quem falou e a reunião.
5. **Semáforo, rota e margem são provisórios** (a validar). Aparecem ao lado da faixa, nunca no lugar dela.

## Seções do v2 (títulos estáveis)

| Título | O que traz | Aparece quando |
|---|---|---|
| Topo (`# Projeto`, **Status**, **Prazo recomendado**, **Faixa**, **Preço**, **Fora da conta**, **Scorecard de qualificação**, **Cliente/projeto**, **Insumos**) | O resumo que a skill de proposta lê primeiro | Sempre |
| Problema e visão geral | Dor, público e proposta de valor | Se preenchido |
| O que o cliente disse (ficha de qualificação) | Cinco critérios (problema, impacto, prioridade, decisores, orçamento) com situação e falas literais | Se `qualificacao` preenchida |
| Perfis de acesso | Quem entra e o que pode | Se preenchido |
| Jornadas confirmadas nas reuniões | Inventário com citação do cliente | Se houver |
| Regras de negócio · Integrações e módulos críticos · Segurança, dados e rastreabilidade | Requisitos já conhecidos | Se preenchido |
| Roadmap: MVP e futuro | Fase, entrega e natureza (só *Prioritário* entra na conta) | Se preenchido |
| Stack proposta · Cronograma sprint a sprint | Premissas e entregas por sprint | Sempre (stack) / se houver |
| Precificação (provisória) | Preço por semana (cheia ou tranquila) pelas fases, margem pelo porte do cliente, equipe por cargo e quantidade só de referência | Se não estiver parado |
| Briefing para o protótipo | Branding e telas | Se houver |
| Pontos em aberto | O que depende de terceiros | Sempre |
| Scorecard de qualificação e decisão de avanço | Semáforo dos cinco critérios, pontas soltas, perguntas da próxima conversa, decisão de avanço, rota sugerida A/B/C (provisória) e sugestão de discovery com PRO | Sempre |
| Checklist técnico | 10 temas pré-preenchidos, o que falta confirmar e as premissas para a proposta | Sempre |
| Perguntas para o cliente (via gerente) | Lacunas viram perguntas em linguagem de conversa | Sempre |
| Mensagem para o revisor de CCE | Pontos de atenção e alertas | Sempre |
| Anexo — Memória do dimensionamento | Régua por fase, suposições, cortes | Sempre |

O markdown de rejeição (`[Rejeição CCE] {projeto}.md`) é outro documento, com formato próprio.

## Histórico

- **v2 (08/12/2026):** o score 0 a 100 foi trocado pelo semáforo do playbook comercial; novas seções *Scorecard de qualificação e decisão de avanço* e *Checklist técnico*; preço por semana com margem pelo porte. Quem lia v1 deve reler o título das seções.

## Como o contrato evolui

- **Acrescentar** seção, linha ou campo opcional **não** muda a versão.
- **Renomear, remover ou mudar o significado** de uma seção ou campo sobe a versão (v2), atualiza `validar_md.py` e avisa quem consome.
- A versão do contrato é independente da versão da skill.

## Nomes de arquivo (convenção)

| Arquivo | Quem gera |
|---|---|
| `[Pré-diagnóstico] {empresa}.md` | skill `preparar-diagnostico` |
| `[Dimensionamento CCE] {projeto}.md` | esta skill |
| `[Rejeição CCE] {projeto}.md` | esta skill |
| `[Protótipo] {projeto}.html` | `scripts/gerar_prototipo.py` |
| `[Roteiro Aprofundamento] {projeto}.md` · `[Requisitos] {projeto}.md` · `[Registro de mudanças] {projeto}.md` | prévias (`previa-aprofundamento.md`) |

Nome do projeto: o mesmo em todos os arquivos, sem `/` nem `:` (viram `-`). **[aberto]** Onde os arquivos ficam guardados (pasta por cliente, SharePoint) ainda não foi decidido.
