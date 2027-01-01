# my_workflows

Wiederverwendbare GitHub-Actions-Workflows für dsactivi-2-Repositories.

## Voraussetzungen

- Secret `OPEN_ROUTER_API_KEY` (OpenRouter-API-Schlüssel) im Ziel-Repo
- Eine `AGENTS.md` im Repo-Root (für Review, Doku-Prüfung, Prompt-Review)

## Einbinden

Die gewünschte `.yml`-Datei in das Ziel-Repo unter `.github/workflows/` kopieren und auf `main` mergen. Die Workflows starten dann automatisch.

---

## PR-Workflows (bei jedem Pull Request)

| Workflow | Datei | Trigger | Was er macht |
|---|---|---|---|
| **PR-Review** | `opencode-review.yml` | PR open + Push | Prüft Code gegen AGENTS.md → ✅/⚠️/❌ |
| **PR-Zusammenfassung** | `opencode-pr-summary.yml` | PR open | Fasst PR in Deutsch zusammen |
| **Doku-Prüfung (§6)** | `opencode-doku-check.yml` | PR open + Push | Prüft §6-Tabelle: fehlende Doku erkennen |
| **Prompt-Review** | `opencode-prompt-review.yml` | Nur Prompt-Dateien | Gesprächsstil, KI-Offenlegung, §5-Leitplanken |
| **Prompt-Längen-Monitor** | `prompt-length-monitor.yml` | Nur Prompt-Dateien | Token-Zahl berechnen, warnen ab 4000/8000 Token |
| **Tool-Vertrag-Prüfung** | `opencode-tool-contract-check.yml` | Nur Tools/Verträge | Code und docs/contracts/ abgleichen |
| **Test-Coverage** | `test-coverage-comment.yml` | Nur agent/ | pytest mit Coverage als Kommentar |
| **Dashboard-Preview** | `dashboard-preview.yml` | Nur dashboard/ | Build + Cloudflare-Preview |
| **Commit-Message-Lint** | `commit-message-lint.yml` | PR open + Push | Conventional Commits prüfen |

## Post-Merge-Workflows (nach Merge auf main)

| Workflow | Datei | Was er macht |
|---|---|---|
| **CHANGELOG-Generator** | `changelog-generator.yml` | CHANGELOG-Eintrag → Follow-up-PR |
| **Post-Merge-Doku** | `opencode-post-merge-doku.yml` | Doku-Lücken → Issue mit prio:p1 + Jetzt dran |

## Issue-Workflows

| Workflow | Datei | Trigger | Was er macht |
|---|---|---|---|
| **Issue-Triage** | `opencode-issue-triage.yml` | Issue open (Owner) | Labels vorschlagen |
| **Label-Auto-Apply** | `label-auto-apply.yml` | Kommentar „bestätige" | Labels automatisch setzen |
| **Issue-Decomposer** | `opencode-issue-decompose.yml` | Kommentar „/zerlegen" | Großes Issue in Teilaufgaben zerlegen |

## Cron-Workflows (zeitgesteuert)

| Workflow | Datei | Zeitplan | Was er macht |
|---|---|---|---|
| **Stale-PR-Reminder** | `stale-pr-reminder.yml` | Täglich 08:00 UTC | PRs >3 Tage ohne Aktivität erinnern |
| **Backlog-Status-Report** | `backlog-status-report.yml` | Montag 07:00 UTC | Wöchentliche Backlog-Übersicht |
| **n8n-Quelltext-Drift** | `n8n-drift-check.yml` | Täglich 06:00 UTC | Code vs. n8n-Live-Stand vergleichen |
| **Airtable-Schema-Drift** | `airtable-schema-drift.yml` | Montag 06:30 UTC | Schema vs. Airtable-Base vergleichen |
| **Branch-Cleanup** | `branch-cleanup.yml` | Sonntag 03:00 UTC | Gemergerte Branches >7 Tage löschen |

---

## Konfiguration

| Variable/Secret | Wo | Wofür |
|---|---|---|
| `OPEN_ROUTER_API_KEY` | Secret | Alle OpenCode-Workflows |
| `CLOUDFLARE_API_TOKEN` | Secret | Dashboard-Preview (optional) |
| `CLOUDFLARE_ACCOUNT_ID` | Secret | Dashboard-Preview (optional) |
| `N8N_API_KEY` | Secret | n8n-Drift-Check (optional) |
| `N8N_BASE_URL` | Variable | n8n-Drift-Check (z. B. https://n8n.activi.io) |
| `AIRTABLE_TOKEN` | Secret | Airtable-Schema-Drift (optional) |
| `AIRTABLE_BASE_ID` | Variable | Airtable-Schema-Drift |
| `BACKLOG_REPORT_ISSUE` | Variable | Issue-Nr. für wöchentlichen Bericht (0 = neues Issue) |

## Sicherheit

- Kein OpenCode-Workflow hat Schreibzugriff auf Code (Read-only-Config)
- API-Key-Leak-Schutz in jeder Ausgabe
- Draft-PRs und Fork-PRs werden übersprungen
- Diff-Größe auf 80–100 KB begrenzt
- Post-Merge-Workflows öffnen PRs/Issues, nie Direktpush
- Branch-Cleanup schützt main und Branches mit offenen PRs
- Drift-Checks erstellen nur Issues, ändern nichts
- Label-Auto-Apply und Issue-Decomposer reagieren nur auf den Owner

## Repo-Wizard

Der Ordner [repo-kit](repo-kit) enthält die versionierten Vorlagen für den Repo-Wizard aus DS-Scripts. Der Projektcheck läuft bei jedem PR und bei Änderungen an main. Der Fehlerworkflow bearbeitet eigene PRs anhand ihrer geprüften Commit-ID. Mit PR_REPAIR_TOKEN kann er Python-Formatierung reparieren. Sonst startet er fehlgeschlagene Jobs einmal neu. PR_FAILURE_POLICY steuert, ob er nach erneutem Fehler kommentiert oder zusätzlich schließt.

## Agenten-Hub und Übergabe

Das [Inventar](HUB.md) beschreibt Triage, Coding, Review, Tests und Dokumentation. Die [Aufrufvorlage](examples/pull-request.yml) bindet den gemeinsamen PR-Workflow in einem Zielrepository ein. Die Einzelvorlagen im Hauptverzeichnis und die Repo-Wizard-Vorlagen unter repo-kit bleiben separat verwendbar. Die Wizards, ZIP-Pakete und die Übergabenotiz liegen in [DS-Scripts](https://github.com/dsactivi-2/DS-Scripts/blob/main/docs/wizard-status.md).

<!-- repo-inventar:start -->
## Inventar aus Git

- `.github/workflows/ai-dispatcher.yml`
- `.github/workflows/inventory.yml`
- `.github/workflows/pr.yml`
- `.github/workflows/project-verification.yml`
- `agents/coder/run.sh`
- `agents/dispatcher/dispatch.py`
- `agents/docs/action.yml`
- `agents/docs/run.sh`
- `agents/review/action.yml`
- `agents/review/model-review.sh`
- `agents/review/model_review.py`
- `agents/review/run.sh`
- `agents/test/action.yml`
- `agents/test/run.sh`
- `agents/triage/run.py`
- `airtable-schema-drift.yml`
- `backlog-status-report.yml`
- `branch-cleanup.yml`
- `changelog-generator.yml`
- `commit-message-lint.yml`
- `config/labels.yml`
- `dashboard-preview.yml`
- `examples/pull-request.yml`
- `label-auto-apply.yml`
- `n8n-drift-check.yml`
- `opencode-doku-check.yml`
- `opencode-issue-decompose.yml`
- `opencode-issue-triage.yml`
- `opencode-post-merge-doku.yml`
- `opencode-pr-summary.yml`
- `opencode-prompt-review.yml`
- `opencode-review.yml`
- `opencode-tool-contract-check.yml`
- `plugins/ds-workflows/.claude-plugin/plugin.json`
- `plugins/ds-workflows/.codex-plugin/plugin.json`
- `plugins/ds-workflows/scripts/check.sh`
- `plugins/ds-workflows/skills/ds-workflows/SKILL.md`
- `prompt-length-monitor.yml`
- `repo-kit/ai-dispatcher.yml`
- `repo-kit/pr-recovery.yml`
- `repo-kit/project-check.yml`
- `repo-kit/recover_pr.py`
- `scripts/requirements.txt`
- `scripts/setup_labels.py`
- `scripts/sync_repo.py`
- `scripts/validate_automation.py`
- `stale-pr-reminder.yml`
- `test-coverage-comment.yml`
- `tests/test_coder_publication.py`
- `tests/test_dispatcher.py`
- `tests/test_inventory.py`
- `tests/test_labels.py`
- `tests/test_pr_recovery.py`
- `tests/test_workflow_selection.py`
<!-- repo-inventar:ende -->
