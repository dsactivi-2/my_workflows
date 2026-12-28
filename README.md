# my_workflows

Wiederverwendbare GitHub-Actions-Workflows für dsactivi-2-Repositories.

## Voraussetzungen

- Secret `OPEN_ROUTER_API_KEY` (OpenRouter-API-Schlüssel) im Ziel-Repo
- Eine `AGENTS.md` im Repo-Root (für Review und Doku-Prüfung)

## Einbinden

Die gewünschte `.yml`-Datei in das Ziel-Repo unter `.github/workflows/` kopieren und auf `main` mergen. Die Workflows starten dann automatisch.

## Workflows

### opencode-review.yml – PR-Review

Automatischer Code-Review per OpenCode. Prüft jeden PR gegen die AGENTS.md-Regeln.

| Eigenschaft | Wert |
|---|---|
| Auslöser | PR geöffnet oder neuer Push |
| Modell | DeepSeek V4.1 Flash (via OpenRouter) |
| Prüft auf | §5 Leitplanken, §6 Doku, §7 Secrets, Sicherheit, Logik |
| Ergebnis | ✅ Kann gemergt werden / ⚠️ Kleinigkeiten / ❌ Blockiert |
| Ausgabe | PR-Kommentar |

### opencode-pr-summary.yml – PR-Zusammenfassung

Fasst jeden neuen PR in verständlichem Deutsch zusammen.

| Eigenschaft | Wert |
|---|---|
| Auslöser | PR geöffnet |
| Modell | DeepSeek V4.1 Flash |
| Liefert | Was ändert sich, betroffene Bereiche, Risiken, nächster Schritt |
| Ausgabe | PR-Kommentar |

### opencode-doku-check.yml – Doku-Prüfung (§6)

Prüft bei jedem PR, ob die Doku-Pflichten aus AGENTS.md §6 eingehalten werden.

| Eigenschaft | Wert |
|---|---|
| Auslöser | PR geöffnet oder neuer Push |
| Modell | DeepSeek V4.1 Flash |
| Prüft | §6-Tabelle: „Wenn X geändert, auch Y aktualisieren" |
| Ergebnis | ✅ Doku vollständig / ⚠️ Ausnahmen begründet / ❌ Doku fehlt |
| Ausgabe | PR-Kommentar |

### opencode-issue-triage.yml – Issue-Triage

Schlägt passende Labels für jedes neue Issue vor.

| Eigenschaft | Wert |
|---|---|
| Auslöser | Issue geöffnet (nur Owner) |
| Modell | DeepSeek V4.1 Flash |
| Schlägt vor | area, type, prio, owner, stage, Backlog-Stufe, blocked |
| Ausgabe | Issue-Kommentar mit Tabelle, Owner bestätigt oder korrigiert |

## Sicherheit

- Kein Workflow hat Schreibzugriff auf Code (nur `contents: read`)
- API-Key-Leak-Schutz: jede Ausgabe wird vor dem Posten geprüft
- Draft-PRs und Fork-PRs werden übersprungen
- Diff-Größe auf 80–100 KB begrenzt
- Kommentar-Größe auf 60.000 Zeichen begrenzt (GitHub-Limit: 65.536)
