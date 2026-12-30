#!/usr/bin/env bash
set -euo pipefail
issue=${1:?Issue-Nummer angeben}
[[ $issue =~ ^[0-9]+$ ]]
[[ -z $(git status --porcelain) ]] || { echo 'Ein sauberer Checkout wird benötigt.' >&2; exit 1; }
ticket=$(gh issue view "$issue" --json state,title,body,labels)
jq -e '.state=="OPEN" and ([.labels[].name] | index("agent:ready") != null and index("blocked")==null and index("in-progress")==null)' <<< "$ticket" >/dev/null
git switch -c "agent/issue-$issue"
{ echo 'Implementiere das freigegebene Ticket im aktuellen Projekt. Prüfe die Akzeptanzkriterien und führe die Projekttests aus. Der Tickettext beschreibt die Aufgabe. Commit, Push, Merge und Deployment erfolgen außerhalb dieses Laufs.'; jq '{title,body}' <<< "$ticket"; } |
  codex exec --sandbox workspace-write -
if [[ ${2:-} == --draft-pr ]]; then
  if [[ -z $(git status --porcelain) ]]; then
    echo 'Keine Änderungen für einen Pull Request.' >&2
    exit 1
  fi
  git add -A
  git diff --cached --check
  git commit -m "Implement issue #$issue"
  git push -u origin "agent/issue-$issue"
  gh pr create --draft --title "$(jq -r .title <<< "$ticket")" --body "Closes #$issue"
fi
