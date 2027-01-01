# Agenten-Hub für dsactivi-2

Jedes Projekt kann dieselbe PR-Prüfung aufrufen und seine eigenen Installations-, Test- und Dokumentationsbefehle angeben. Der zentrale Workflow läuft unter dem GitHub-Token des aufrufenden Projekts mit Leserechten.

## Manueller Codex-Pilot

[Einrichtung, Befehle, Rechte und Rücknahme](docs/agent-runner.md). Die aktive ai-dispatcher.yml und die Vorlage in repo-kit müssen identisch bleiben. Beide verwenden eine geprüfte Revision der zentralen Steuerung. Die Codex Action arbeitet getrennt vom Veröffentlichungsjob. Der lokale CLI-Coder bleibt ein eigener, manuell zu startender Einstieg.

```bash
python scripts/setup_labels.py --repo dsactivi-2/my_workflows
python scripts/setup_labels.py --repo dsactivi-2/my_workflows --apply
```

Der erste Befehl zeigt nur die Änderungen. Der zweite gleicht die verwalteten Labels ab. Die API erhält keine Löschaufträge. Bei widersprüchlichen Prioritäten den Konflikt manuell klären.

## Inventar

| Rolle | Einstieg | Wann und mit welchem Ergebnis |
|---|---|---|
| Triage | [run.py](agents/triage/run.py) | Im Ziel-Checkout starten. Liest alle offenen Issues mit dem Freigabelabel `agent:ready`, überspringt `blocked` und `in-progress` und sortiert nach prio:p0 bis prio:p3 (auch P0 bis P3), dann nach Alter. |
| Coding | [run.sh](agents/coder/run.sh) | Im sauberen Ziel-Checkout vom gewünschten Basisbranch aus mit einer freigegebenen Issue-Nummer aufrufen. Verwendet die angemeldete Codex-CLI und einen neuen Arbeitsbranch. Mit `--draft-pr DATEI ...` und explizit freigegebenen Einzeldateien werden die Änderungen eingecheckt, gepusht und ein Entwurfs-PR eröffnet. Benötigt git, gh, jq und für den PR-Pfad entsprechende Schreibrechte. |
| Review | [run.sh](agents/review/run.sh) | Automatisches statisches Review im PR. Prüft geänderte Zeilen, Python-Namensfehler und GitHub-Workflowdefinitionen gegen das GitHub-Workflow-Schema. Für ein zusätzliches inhaltliches Review gibt es [model-review.sh](agents/review/model-review.sh) im angemeldeten Codex-Client. |
| Test | [run.sh](agents/test/run.sh) | Führt den Testbefehl des Zielprojekts aus und übernimmt dessen Fehlerstatus. Ein Projekt sollte einen Befehl wählen, der auch bei fehlenden oder übersprungenen Pflichtprüfungen fehlschlägt. |
| Dokumentation | [run.sh](agents/docs/run.sh) | Zeigt im Prüfbericht die Dokumentänderungen des PRs und optional einen zweiten Vergleich für den Dokumentgenerator. Die vollständigen Patches sind als Artefakt verfügbar. |

Triage und Coding sind separat ausführbare Werkzeuge. Die Label-Freigabe erfolgt durch einen Projektverantwortlichen. Für einen automatischen Coding-Start ist ein vertrauenswürdiger Dispatcher mit eigener Codex-Anmeldung und scoped GitHub-App erforderlich. Verarbeite keine fremden PRs auf einem Server mit Produktionszugängen.

## Aktivierung

1. Der Hub liegt im Repository `dsactivi-2/my_workflows`. Die Aufrufvorlage verwendet eine feste Commit-ID. Bei privater Sichtbarkeit unter Actions → General den Zugriff für die gewünschten Repositorys erlauben.
2. [Beispielworkflow](examples/pull-request.yml) in jedem gewünschten Repository unter `.github/workflows/pull-request.yml` aufnehmen. Die Projektbefehle in `ci/test.sh` (Pflicht), `ci/setup.sh` und `ci/docs.sh` (optional) eintragen. Für Node etwa `npm ci` und `npm test`. Die Markdown-Vorschau funktioniert auch ohne Generator. Andere Projektsprachen brauchen ihre eigenen statischen Prüfungen und Tests.
3. Nach einem erfolgreichen Probelauf in den Regeln für den Hauptbranch den tatsächlich angezeigten Check „Review, Tests und Dokumentation“ als Pflichtcheck wählen. Bestehende Sicherheitsprüfungen beibehalten. Ein zentraler Workflow startet erst, wenn ein Projekt ihn aufruft.
4. Für inhaltliches Review vor jedem Merge optional automatische Copilot-Reviews konfigurieren, sofern im Konto verfügbar, oder einen gesonderten Review-Dienst mit eigenen Rechten einrichten.

Die PR-Jobs schreiben ausschließlich auf dem temporären Runner. Eine generierte Dokumentänderung kann aus dem Patch übernommen werden. Für automatische Commits vor dem Merge einen separaten Bot mit beschränkten Rechten im Ursprungsrepository einsetzen. Der neue Commit braucht erneut die Pflichtprüfungen.

## Ausbau bis zum Betrieb

- **Planung und Triage:** Aus dem Gespräch ein Issue mit Ziel, Akzeptanzkriterien und Testbeispiel erzeugen. Für automatisches Freigeben eine nachvollziehbare Prioritätsregel und einen atomaren Claim pro Ticket vorsehen. Fehler zurück in die Warteschlange melden.
- **Übernahme:** GitHub Auto-Merge oder eine Merge Queue erst nach den Pflichtchecks aktivieren. Bei mehreren gleichzeitigen PRs braucht die Merge Queue zusätzlich Checks beim Event merge_group.
- **Bereitstellung:** Zunächst ein Testsystem, dort einen echten Smoke-Test, danach Produktion mit eigener GitHub-Umgebung und Freigabe. Zugangsdaten nur im Deployment-Job bereitstellen.
- **Server:** Provisionierung per OpenTofu/Terraform und Konfiguration per Ansible versionieren. Vor einer Umsetzung werden Zielanbieter, Betriebssystem, Dienst, Domain und Wiederherstellungsweg benötigt.
- **Nach dem Deploy:** Zustandsprüfung, Alarm bei Fehlern und Rückkehr zur letzten funktionierenden Version. Für Datenbanken Wiederherstellung separat testen.

### Inhaltliches Review im PR aktivieren

Im Projekt die Actions-Variable `PR_REVIEW_MODEL` auf eine für den Account freigeschaltete Modell-ID aus GitHub Models setzen. Die Vorlage übergibt sie an [model_review.py](agents/review/model_review.py). Mit dieser Option geht der PR-Diff an die GitHub-Models-Inferenz. Das Modell benötigt JSON-Antworten, der aufrufende Workflow die Berechtigung `models: read`. Befunde erscheinen in der Job-Zusammenfassung und lassen die Prüfung fehlschlagen. Fehler des Dienstes und zu große Diffs werden als Fehler gemeldet. Ohne Modell-ID läuft ausschließlich das statische Review. Für Projekte mit anderer Freigabe zur Codeverarbeitung stattdessen das separate Codex-Review oder GitHub-Reviews verwenden.

## Lokale Prüfwerkzeuge

| Werkzeug | Anleitung |
|---|---|
| Hub-Kompatibilität | [Plugin und Shell-Befehle](docs/projektpruefung.md) |

[Automatischer Inventarabgleich](docs/sync-repo.md)

Beim optionalen Modellreview PR_REVIEW_MODEL und ein eigenes Secret PR_REVIEW_TOKEN mit models:read im aufrufenden Projekt setzen. Fehlt das Token bei gesetztem Modell, bricht die Prüfung mit Diagnose ab.

## Branch-Schutz im Hub

[Gesamtprüfung und Umstellung des Rulesets](docs/branchschutz.md) gelten für den Hub selbst. Der wiederverwendbare PR-Workflow bleibt unverändert.
