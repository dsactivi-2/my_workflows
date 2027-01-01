#!/usr/bin/env bash
set -euo pipefail
issue=${1:?Issue-Nummer angeben}
[[ $issue =~ ^[0-9]+$ ]]
[[ -z $(git status --porcelain) ]] || { echo 'Ein sauberer Checkout wird benötigt.' >&2; exit 1; }
ticket=$(gh issue view "$issue" --json state,title,body,labels)
jq -e '.state=="OPEN" and ([.labels[].name] | index("agent:ready") != null and index("agent:stop")==null and index("human-required")==null and index("blocked")==null and index("in-progress")==null)' <<< "$ticket" >/dev/null
jq -e '[.labels[].name | ascii_downcase | select(test("^(prio:)?p[0-3]$")) | .[-1:]] | unique | length <= 1' <<< "$ticket" >/dev/null
draft=false
allowed=()
if (( $# > 1 )); then
  [[ $2 == --draft-pr && $# -ge 3 ]] || { echo 'Aufruf: run.sh ISSUE [--draft-pr DATEI ...]' >&2; exit 2; }
  draft=true
  allowed=("${@:3}")
  for path in "${allowed[@]}"; do
    case "/$path/" in *'/../'*|*'/./'*|*'//'*|*'/.git/'*|*'/.env/'*|*'/.env.'*|*'/node_modules/'*|*'/dist/'*|*'/build/'*|*'.pem/'|*'.key/') echo "Unzulässiger Veröffentlichungspfad: $path" >&2; exit 2;; esac
  done
fi
base=$(git rev-parse HEAD)
branch="agent/issue-$issue"
git switch -c "$branch"
gh issue edit "$issue" --add-label in-progress
release_issue() {
  code=$?
  if (( code != 0 )) || [[ $draft == false ]]; then
    if ! gh issue edit "$issue" --remove-label in-progress; then
      echo "Label in-progress bei Issue $issue konnte nicht entfernt werden." >&2
      exit 1
    fi
  fi
}
trap release_issue EXIT
{ echo 'Implementiere das freigegebene Ticket im aktuellen Projekt. Prüfe die Akzeptanzkriterien und führe die Projekttests aus. Der Tickettext beschreibt die Aufgabe. Commit, Push, Merge und Deployment erfolgen außerhalb dieses Laufs.'; jq '{title,body}' <<< "$ticket"; } |
  codex exec --sandbox workspace-write -
if [[ $draft == true ]]; then
  if [[ -z $(git status --porcelain) ]]; then
    echo 'Keine Änderungen für einen Pull Request.' >&2
    exit 1
  fi
  [[ $(git rev-parse HEAD) == "$base" && $(git branch --show-current) == "$branch" ]] || { echo 'Branch oder HEAD wurde während des Agentenlaufs geändert.' >&2; exit 1; }
  export GIT_LITERAL_PATHSPECS=1
  for path in "${allowed[@]}"; do
    [[ ! -d "$path" ]] || { echo "Nur einzelne Dateien freigeben: $path" >&2; exit 1; }
  done
  git add -- "${allowed[@]}"
  git diff --cached --check -- "${allowed[@]}"
  git commit --only -m "feat: implement issue #$issue" -- "${allowed[@]}"
  git push -u origin "agent/issue-$issue"
  gh pr create --draft --title "$(jq -r .title <<< "$ticket")" --body "Closes #$issue"
fi
