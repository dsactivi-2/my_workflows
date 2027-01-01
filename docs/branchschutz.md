# Branch-Schutz für my_workflows

Die Gesamtprüfung benötigt Hub-Kompatibilität und Workflow-Sicherheit, Schema und Code. Der bisherige Pflichtcheck „Prüfungen (Mac)“ fehlte beim Vergleich auf main und PR #5. Vor der Umstellung klären, ob noch eine externe Mac-Prüfung vorgesehen ist. Falls ja, diese zusätzlich erhalten. Vor der ersten verpflichtenden Freigabe einen zweiten berechtigten Reviewer sicherstellen. Bei PRs des Eigentümers muss auch ein anderer Code Owner verfügbar sein.

Der Job **DS Gesamtprüfung** akzeptiert ausschließlich erfolgreiche Pflichtjobs. Die Evaluation läuft auch nach Fehlern. Ein abgebrochener Lauf ist keine Freigabe. Der Job hat keine Tokenrechte. Der Workflow startet auf Pull Requests und nach Änderungen an main.

## GitHub-Regel umstellen

Die [Zielkonfiguration](../.github/main-ruleset.json) ist eine Vorlage. GitHub übernimmt sie nicht automatisch beim Merge. Nur mit administrativem Zugriff anwenden.

1. In einem PR einen roten und danach grünen Gesamtjob bestätigen. Offene ältere PRs für die neue Prüfung aktualisieren. CODEOWNERS gilt erst ab Aufnahme auf dem Basisbranch. Vorher einen unabhängigen Reviewer mit Schreibrecht und für spätere PRs passende Code Owner sicherstellen.
2. Aktuelle Regeln einschließlich weiterer Schutzregeln kontrollieren. Den bisherigen Stand außerhalb des Repos sichern und bei zwischenzeitlichen Änderungen die Vorlage aktualisieren. Bestehende strengere Regeln erhalten. Eine Aktualisierung per PUT ersetzt das Ruleset.
3. Im Repository [Ruleset 30736439](https://github.com/dsactivi-2/my_workflows/rules/30736439) mit der Vorlage abgleichen. Es verlangt eine unabhängige Zustimmung, neue Zustimmung nach Änderungen, Code-Owner-Review, gelöste Diskussionen und den aktuellen Stand mit erfolgreichem GitHub-Actions-Check. Keine dauerhaften Ausnahmen. Keine Administratorrechte an den CI-Job vergeben.

```bash
rule=repos/dsactivi-2/my_workflows/rulesets/30736439
gh api "$rule" > "$HOME/my_workflows-30736439-vorher.json"
# Erst nach Prüfung der Voraussetzungen die folgende Änderung ausführen.
gh api --method PUT "$rule" --input .github/main-ruleset.json
gh api repos/dsactivi-2/my_workflows/rules/branches/main
```

## Abnahme und Rücknahme

Mit einem separaten PR ohne Merge belegen, dass eine fehlende Zustimmung sperrt. Nach unabhängiger Zustimmung einen Folgecommit pushen und die erneute Sperre prüfen. Bei unbeabsichtigter Blockade mit einem administrativen Konto gezielt die fehlerhafte Regel anhand des gesicherten Stands korrigieren. Vor einer Entfernung des Workflows zuerst einen geprüften Ersatz als Pflichtcheck einrichten.
