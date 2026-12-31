#!/usr/bin/env bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
export PYTHONDONTWRITEBYTECODE=1
while IFS= read -r -d '' file; do
  bash -n "$file"
done < <(git ls-files -z -- '*.sh')
python -m unittest discover -s tests -v
