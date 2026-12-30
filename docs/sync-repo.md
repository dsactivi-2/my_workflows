# Inventar nach einem Merge

Ab Plugin-Version 1.1.0 liest der Workflow bei jeder Änderung auf main die von Git verwalteten Dateien. Die Liste in AGENTS.md, CLAUDE.md und den Plugin-Skills enthält unter anderem Shell-Befehle, Python-Werkzeuge, Userscripts und Workflows. Beschreibungen und Regeln außerhalb der markierten Bereiche bleiben erhalten. Codex-Plugin-Manifeste unter plugins/ sind die Quelle für Name, Beschreibung und Version. Die Synchronisierung aktualisiert die Claude-Manifeste und beide lokalen Plugin-Kataloge.

Lokal im Projektordner mit Python 3.11+ und Git ausführen. Neue Dateien zuerst mit Git vormerken. Mit `python3 scripts/sync_repo.py --check` die Abweichungen anzeigen, mit `python3 scripts/sync_repo.py` anwenden. Der Prüflauf meldet bei Abweichungen Status 1.

Auf GitHub öffnet oder aktualisiert der Workflow bei Änderungen einen eigenen Pull Request. Dafür muss unter Settings → Actions → General die Option zum Erstellen von Pull Requests durch GitHub Actions erlaubt sein. Je nach GitHub-Konfiguration müssen Prüfungen eines Bot-PRs manuell freigegeben oder angestoßen werden. Ein verworfener Inventar-PR lässt sich durch erneutes Starten des Workflows wiederherstellen. Fachliche Anleitungen, neue Skills und ausführbare Werkzeuge werden weiterhin im jeweiligen Fach-PR entwickelt und geprüft.
