# fluxo-skills

Skills de Claude da Artefato para a Fluxo. Repositório **privado**; edições são feitas aqui, não localmente.

Dois plugins, um por coordenação: `cce` (software) e `pro` (processos). Cada skill é uma pasta com `SKILL.md` na raiz e pode ser usada separadamente.

## Conteúdo

| Plugin | Skill | O que faz |
|---|---|---|
| `cce` | `dimensionamento-cce` | Lê a transcrição da reunião de diagnóstico e devolve um markdown com faixa de semanas (otimista, provável, conservador), jornadas, preço provisório, perguntas ao cliente e mensagem para o revisor. Esse markdown (contrato v1) traz a ficha de qualificação, o score de segurança e a decisão de avanço, alimenta a skill de proposta e, opcionalmente, gera um protótipo navegável. Inclui prévias (roteiro e requisitos do aprofundamento, registro de mudanças) e a sub-skill de precificação. |
| `cce` | `preparar-diagnostico` | Antes do Diagnóstico: pesquisa pública da empresa, hipóteses de gargalo, cases, benchmarks com fonte, perguntas por critério da ficha e roteiro da reunião. |
| `cce` | `revisar-diagnostico` | Revisa a condução do Diagnóstico ou do aprofundamento a partir da transcrição. **Uso privado** do gerente que conduziu. |
| `pro` | `dimensionamento-pro` | Dimensiona o projeto de processos pela régua v1.2: fluxos com pontuação de complexidade, trilha, marcha do câmbio, três cenários de prazo por fase (Exploração, Construção, Resolução), SIPOC, artefato de uso, premissas de ROI e perguntas. **Não calcula preço.** Gera `resultado.json` e `scripts/calibrar.py` (planejado × real). |
| `pro` | `precificacao-pro` | Calcula as três opções de preço e as parcelas, com a conta aberta e o checklist de revisão do coordenador de negócios. Só roda com o dimensionamento marcado como aprovado. Entrada: `resultado.json` do dimensionamento. |
| `pro` | `calculadora-roi-pro` | Gera a calculadora de ROI (HTML único, design system da Fluxo): custo da dor com a conta aberta, ganho de cada opção calculado pelos efeitos sobre as premissas do cliente (nunca uma porcentagem solta), payback e custo de não fazer nada em 12 meses. Premissas, linhas e efeitos nascem do dimensionamento e do linguajar do cliente. Inclui a preparação do aprofundamento. |
| `pro` | `proposta-pro` | Monta a proposta de PRO em PPTX editável (PDF só sob pedido), até 13 slides, com Voz do cliente, Custo da dor e notas do apresentador. Não calcula prazo nem preço. |

Detalhes da cadeia de PRO, entradas e saídas de cada skill: [`plugins/pro/README.md`](plugins/pro/README.md).

Estado: `cce` v0, com pesos da régua de partida, **não calibrados para a CCE** (ver `plugins/cce/skills/dimensionamento-cce/README.md` e `CHANGELOG.md`). `pro` na régua v1.2.

## Estrutura

```
.claude-plugin/marketplace.json          # catálogo (marketplace), um item por plugin
scripts/empacotar_skill.sh               # zipa uma skill (SKILL.md na raiz) para upload no claude.ai
plugins/cce/.claude-plugin/plugin.json   # manifesto do plugin cce
plugins/cce/skills/dimensionamento-cce/  # a skill (SKILL.md na raiz da pasta)
plugins/cce/skills/preparar-diagnostico/
plugins/cce/skills/revisar-diagnostico/
plugins/pro/.claude-plugin/plugin.json   # manifesto do plugin pro
plugins/pro/README.md                    # índice e cadeia das skills de PRO
plugins/pro/CHANGELOG.md
plugins/pro/skills/dimensionamento-pro/
plugins/pro/skills/precificacao-pro/
plugins/pro/skills/calculadora-roi-pro/
plugins/pro/skills/proposta-pro/
```

## Instalar (Claude Code)

Precisa de acesso de leitura a este repositório (convite como colaborador). Cada plugin instala sozinho:

```
claude plugin marketplace add EduardoLDB2001/fluxo-skills
claude plugin install cce@fluxo-skills
claude plugin install pro@fluxo-skills
```

Atualizar depois de novas versões: `claude plugin marketplace update fluxo-skills`.

## Instalar (claude.ai, por upload)

Para usar uma skill separadamente, sem o plugin inteiro:

1. Gere o zip da skill (a pasta da skill, com SKILL.md dentro): `scripts/empacotar_skill.sh plugins/pro/skills/precificacao-pro` (cria `precificacao-pro.skill` na pasta atual). Para o CCE, vale também o `.zip` da última **Release**.
2. Em **Customize > Skills**, envie o arquivo. O recurso exige code execution ligado.
3. A skill fica privada na sua conta até alguém com permissão compartilhá-la. Se já existir uma skill de mesmo nome, o upload a substitui.

## Usar

- **CCE:** cole a transcrição da reunião de diagnóstico no chat e peça "dimensione este projeto" (ou "cabe em X semanas?"). A skill devolve o markdown e, no fim, os **próximos passos** para você escolher.
- **PRO:** cole a transcrição, a ficha ou as anotações do diagnóstico e peça "dimensione este projeto". Depois da validação do dimensionamento, use as outras skills na ordem do README do plugin (`plugins/pro/README.md`). Cada uma também roda sozinha, se você já tiver a entrada dela.

## Editar

1. Crie um branch e altere os arquivos da skill em `plugins/<plugin>/skills/<skill>/`.
2. **cce:** atualize `VERSION` e a linha "Versão desta skill" do `SKILL.md` (AAAA-MM-DD.n), o `CHANGELOG.md` e o `version` do `plugins/cce/.claude-plugin/plugin.json` no formato `AAAA.MMDD.n` (ex.: 2026-12-04.2 vira 2026.1204.2). O teste `scripts/testar_exemplos.py` confere os três.
3. **pro:** atualize o `VERSION` da skill (AAAA-MM-DD.n), a versão no título do `SKILL.md` (quando houver), o `plugins/pro/CHANGELOG.md` e o `version` de `plugins/pro/.claude-plugin/plugin.json` (`AAAA.MMDD.n`). Rode os exemplos de cada skill antes do pull request (comandos no README do plugin).
4. Abra um pull request e mescle em `main`.
