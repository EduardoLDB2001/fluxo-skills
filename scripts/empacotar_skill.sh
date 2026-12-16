#!/usr/bin/env bash
# Zipa uma skill com a pasta da skill (SKILL.md dentro dela), para upload em claude.ai (Customize > Skills).
# Uso: scripts/empacotar_skill.sh plugins/pro/skills/precificacao-pro [pasta_de_saida]
# Cria <nome-da-skill>.skill na pasta de saída (padrão: pasta atual). Ignora __pycache__.
set -euo pipefail

skill_dir="${1:?uso: empacotar_skill.sh <pasta-da-skill> [pasta-de-saida]}"
out_dir="${2:-.}"

[ -f "$skill_dir/SKILL.md" ] || { echo "erro: $skill_dir/SKILL.md não existe" >&2; exit 1; }

nome="$(basename "$skill_dir")"
mkdir -p "$out_dir"
destino="$(cd "$out_dir" && pwd)/$nome.skill"
rm -f "$destino"

# Dentro do zip fica <nome>/SKILL.md, <nome>/scripts/...
(cd "$(dirname "$skill_dir")" && zip -qr "$destino" "$nome" -x '*/__pycache__/*' '*.pyc' '*/.DS_Store')

echo "gerado: $destino"
