#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
eval_root="$(cd "${script_dir}/.." && pwd)"
artifact_dir="${eval_root}/artifacts/red"

mkdir -p "${artifact_dir}"

"${script_dir}/promptfoo.sh" eval --no-cache --no-table \
  -c packages/designing-semantic-model-baseline/skill-designing-semantic-model-baseline.yaml \
  -o "${artifact_dir}/designing-semantic-model-baseline.json"

"${script_dir}/promptfoo.sh" eval --no-cache --no-table \
  -c packages/authoring-dax-measures-baseline/skill-authoring-dax-measures-baseline.yaml \
  -o "${artifact_dir}/authoring-dax-measures-baseline.json"

"${script_dir}/promptfoo.sh" eval --no-cache --no-table \
  -c packages/validating-semantic-model-baseline/skill-validating-semantic-model-baseline.yaml \
  -o "${artifact_dir}/validating-semantic-model-baseline.json"

echo "RED baseline artifacts written to ${artifact_dir}"
