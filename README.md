# fluxo-skills

Skills de Claude da Artefato para a Fluxo. Repositório **privado**; edições são feitas aqui, não localmente.

## Conteúdo

| Plugin | Skill | O que faz |
|---|---|---|
| `cce` | `dimensionamento-cce` | Lê a transcrição da reunião de diagnóstico e devolve um markdown com faixa de semanas (otimista, provável, conservador), jornadas, preço provisório, perguntas ao cliente e mensagem para o revisor. Esse markdown alimenta a skill de proposta e, opcionalmente, gera um protótipo navegável. |

Estado: v0. Os pesos da régua são de partida e **não foram calibrados para a CCE** (ver `plugins/cce/skills/dimensionamento-cce/README.md` e `CHANGELOG.md`).

## Estrutura

```
.claude-plugin/marketplace.json          # catálogo (marketplace)
plugins/cce/.claude-plugin/plugin.json   # manifesto do plugin
plugins/cce/skills/dimensionamento-cce/  # a skill (SKILL.md na raiz da pasta)
```

## Instalar (Claude Code)

Precisa de acesso de leitura a este repositório (convite como colaborador).

```
claude plugin marketplace add EduardoLDB2001/fluxo-skills
claude plugin install cce@fluxo-skills
```

Atualizar depois de novas versões: `claude plugin marketplace update fluxo-skills`.

## Instalar (claude.ai, por upload)

1. Baixe o `.zip` da última **Release** (a pasta `dimensionamento-cce` zipada, com `SKILL.md` na raiz).
2. Em **Customize > Skills**, envie o zip. O recurso exige code execution ligado.
3. A skill fica privada na sua conta até alguém com permissão compartilhá-la.

## Usar

Cole a transcrição da reunião de diagnóstico no chat e peça "dimensione este projeto" (ou "cabe em X semanas?"). A skill devolve o markdown e, no fim, os **próximos passos** para você escolher.

## Editar

1. Crie um branch, altere os arquivos em `plugins/cce/skills/dimensionamento-cce/`.
2. Atualize `VERSION` e a linha "Versão desta skill" do `SKILL.md` (AAAA-MM-DD.n), o `CHANGELOG.md` e o `version` do `plugins/cce/.claude-plugin/plugin.json` no formato `AAAA.MMDD.n` (ex.: 2026-12-04.2 vira 2026.1204.2). O teste `scripts/testar_exemplos.py` confere os três.
3. Abra um pull request e mescle em `main`.
