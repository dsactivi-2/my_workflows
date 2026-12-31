#!/usr/bin/env bash
set -euo pipefail
git diff --check "$BASE" HEAD
venv=$(mktemp -d)
python3 -m venv "$venv"
"$venv/bin/pip" -q install 'ruff==0.17.8' 'check-jsonschema==0.33.3'
# Check changed Python files, including names containing spaces.
git diff -z --name-only --diff-filter=ACMR "$BASE" HEAD -- '*.py' |
  xargs -0 -r "$venv/bin/ruff" check --isolated --select F821,F822,F823 --
git ls-files -z -- '.github/workflows/*.yml' '.github/workflows/*.yaml' |
  xargs -0 -r "$venv/bin/check-jsonschema" --builtin-schema vendor.github-workflows
