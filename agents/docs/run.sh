#!/usr/bin/env bash
set -euo pipefail
# Isolate generation from any build/test output in the caller checkout.
preview=$(mktemp -d)
git worktree add --quiet --detach "$preview" HEAD
trap 'git worktree remove --force "$preview"' EXIT
cd "$preview"
paths=(':(glob)**/*.md' ':(glob)docs/**' ':(glob)wiki/**' ':(glob)**/*.rst')
summary() {
  local title=$1
  shift
  echo "### $title" >> "$GITHUB_STEP_SUMMARY"
  git diff --stat "$@" -- "${paths[@]}" >> "$GITHUB_STEP_SUMMARY"
  git diff --no-ext-diff --no-color "$@" -- "${paths[@]}" > "$RUNNER_TEMP/$title.patch"
  if [[ -s "$RUNNER_TEMP/$title.patch" ]]; then
    python3 - "$RUNNER_TEMP/$title.patch" >> "$GITHUB_STEP_SUMMARY" <<'PY'
from pathlib import Path
import html, sys
with Path(sys.argv[1]).open(errors='replace') as patch:
    text = patch.read(16001)
print('<pre>' + html.escape(text[:16000]) + '</pre>')
if len(text) > 16000:
    print('Vorschau gekürzt. Der vollständige Patch liegt im Artefakt.')
PY
  else
    echo 'Keine Änderungen an Dokumenten.' >> "$GITHUB_STEP_SUMMARY"
  fi
}
summary PR-Dokumentation "$BASE" HEAD
if [[ -n $DOCS_COMMAND ]]; then
  bash -euo pipefail -c "$DOCS_COMMAND"
  git add -A -- .
  summary Generierte-Dokumentation --cached HEAD
fi
