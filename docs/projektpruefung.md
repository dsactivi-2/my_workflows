# Projektprüfung für my_workflows

Plugin-Version 1.2.0. Jede erfolgreiche Prüfung auf main speichert den eingecheckten Quellstand als ZIP mit vollständiger Git-Commit-ID und SHA-256-Prüfsumme. Download unter GitHub → Actions → Projektprüfung → Artifacts, solange die Aufbewahrungsfrist läuft. Jeder Git-Commit bleibt als eigener Stand adressierbar.

## Lokal ausführen

Benötigt werden Git, Bash und Python 3.13. Befehle im Projektverzeichnis ausführen.

```bash
bash plugins/ds-workflows/scripts/check.sh
```

Agenteninventar, Shell-Befehle und PR-Reparatur prüfen. Ein Fehler beendet den Befehl mit dem Fehlercode und der Ausgabe des betroffenen Werkzeugs. Temporäre Testprojekte werden verworfen. Die Prüfung löst keinen Deploy aus.

## Agenten

Der Skill steht unter `plugins/ds-workflows/skills/ds-workflows/SKILL.md`. Codex- und Claude-Plugin-Manifeste liegen im selben Plugin-Verzeichnis. Für Claude Code lokal mit `claude --plugin-dir ./plugins/ds-workflows` starten. Für die direkte Ausführung des Shell-Befehls genügt der Checkout.

[Workflow-Sicherheit und Schema](validate-automation.md) · [Inventarabgleich](sync-repo.md)
