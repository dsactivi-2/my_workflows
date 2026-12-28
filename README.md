# my_workflows

Wiederverwendbare GitHub-Actions-Workflows für dsactivi-2-Repositories.

## Voraussetzungen

- Secret `OPEN_ROUTER_API_KEY` (OpenRouter-API-Schlüssel) im Ziel-Repo
- Eine `AGENTS.md` im Repo-Root (für Review, Doku-Prüfung, Prompt-Review)

## Einbinden

Die gewünschte `.yml`-Datei in das Ziel-Repo unter `.github/workflows/` kopieren und auf `main` mergen. Die Workflows starten dann automatisch.

## Workflows

### PR-Workflows (bei jedem Pull Request)

| Workflow | Datei | Auslöser | Was er macht |
|---|---|---|---|
| **PR-Review** | `opencode-review.yml` | PR open + Push | Prüft Code gegen AGENTS.md → ✅/⚠️/❌ |
| **PR-Zusammenfassung** | `opencode-pr-summary.yml` | PR open | Fasst PR in Deutsch zusammen: Was, Bereiche, Risiken |
| **Doku-Prüfung (§6)** | `opencode-doku-check.yml` | PR open + Push | Prüft §6-Tabelle: fehlende Doku erkennen |
| **Prompt-Review** | `opencode-prompt-review.yml` | PR open + Push (nur Prompt-Dateien) | Prüft Gesprächsstil, KI-Offenlegung, §5-Leitplanken |
| **Test-Coverage** | `test-coverage-comment.yml` | PR open + Push (nur agent/) | Führt pytest mit Coverage aus, postet Ergebnis |
| **Dashboard-Preview** | `dashboard-preview.yml` | PR open + Push (nur dashboard/) | Baut Dashboard, deployt Preview auf Cloudflare |

### Post-Merge-Workflows (nach Merge auf main)

| Workflow | Datei | Was er macht |
|---|---|---|
| **CHANGELOG-Generator** | `changelog-generator.yml` | Erzeugt CHANGELOG-Eintrag, öffnet Follow-up-PR |
| **Post-Merge-Doku** | `opencode-post-merge-doku.yml` | Prüft Doku-Lücken, erstellt Issue bei Fehlern |

### Issue-Workflows

| Workflow | Datei | Auslöser | Was er macht |
|---|---|---|---|
| **Issue-Triage** | `opencode-issue-triage.yml` | Issue open (Owner) | Schlägt Labels vor: area, type, prio, owner, Backlog |
| **Label-Auto-Apply** | `label-auto-apply.yml` | Kommentar "bestätige" | Setzt die vorgeschlagenen Labels automatisch |

### Cron-Workflows (zeitgesteuert)

| Workflow | Datei | Zeitplan | Was er macht |
|---|---|---|---|
| **Stale-PR-Reminder** | `stale-pr-reminder.yml` | Täglich 08:00 UTC | Erinnert an PRs ohne Aktivität seit >3 Tagen |
| **Backlog-Status-Report** | `backlog-status-report.yml` | Montag 07:00 UTC | Wöchentliche Übersicht: Issues nach Stufe, Prio, Owner |

## Konfiguration

| Variable/Secret | Wo | Wofür |
|---|---|---|
| `OPEN_ROUTER_API_KEY` | Secret | Alle OpenCode-Workflows |
| `CLOUDFLARE_API_TOKEN` | Secret | Dashboard-Preview (optional) |
| `CLOUDFLARE_ACCOUNT_ID` | Secret | Dashboard-Preview (optional) |
| `BACKLOG_REPORT_ISSUE` | Variable | Issue-Nr. für wöchentlichen Bericht (0 = neues Issue) |

## Sicherheit

- Kein OpenCode-Workflow hat Schreibzugriff auf Code (Read-only-Config: `edit: deny`, `write: deny`, `bash: deny`)
- API-Key-Leak-Schutz: jede Ausgabe wird vor dem Posten geprüft
- Draft-PRs und Fork-PRs werden übersprungen
- Diff-Größe auf 80–100 KB begrenzt
- Kommentar-Größe auf 60.000 Zeichen begrenzt (GitHub-Limit: 65.536)
- Post-Merge-Workflows öffnen PRs/Issues, pushen nie direkt auf main
- Label-Auto-Apply reagiert nur auf den Repo-Owner
