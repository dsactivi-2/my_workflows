# my_workflows

Wiederverwendbare GitHub-Actions-Workflows für dsactivi-2-Repositories.

## Workflows

### opencode-review.yml

Automatischer Code-Review per OpenCode (DeepSeek V4.1 Flash via OpenRouter).
Prüft jeden PR gegen die AGENTS.md-Regeln und postet das Ergebnis als Kommentar.

**Voraussetzungen im Ziel-Repo:**
- Secret `OPEN_ROUTER_API_KEY` (OpenRouter-API-Schlüssel)
- Eine `AGENTS.md` im Repo-Root

**Einbinden:** Die Datei `opencode-review.yml` in das Ziel-Repo unter `.github/workflows/` kopieren.
