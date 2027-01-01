# DS Codex Pilot · AP 02 und AP 06

## Freigabe

Die beiden öffentlichen Repositories verwenden denselben [Hub](https://github.com/dsactivi-2/my_workflows) mit einer festen Commit-ID. Erst den Hub prüfen und übernehmen, dann DS-Scripts. Bei Squash-Merges die referenzierte Hub-Revision vor dem Löschen des Quellbranches dauerhaft über eine geprüfte Release-Referenz verfügbar halten oder die SHA in beiden Aufrufern und im Wizard auf den übernommenen Stand aktualisieren.

1. AP 01 abschließen. Für main müssen unabhängige Zustimmung und Pflichtchecks greifen. Kein Bypass für die App. Die Identität darf auch nach einem Review nicht selbst mergen. Falls nötig Updates von main auf Menschen begrenzen. Das Installationsrecht für Contents allein erzwingt diese Trennung nicht.
2. In jedem Repo die Labels abgleichen. Der Hub liefert config/labels.yml als JSON-kompatibles YAML. Die Statuswechsel darin dokumentieren den gesamten Zielprozess. Dieser Pilot endet bei agent:testing. Reviews und Freigabe bleiben manuell.
3. Eine eigene GitHub App auf die zwei Repos begrenzen. Contents und Pull requests schreibend, Issues lesend. Keine Administration, Workflows, Deployments oder Secrets. In GitHub Actions die Variable DS_APP_ID setzen. Das Secret DS_APP_PRIVATE_KEY ausschließlich im geschützten Environment ds-publish hinterlegen. Nur main als Quelle zulassen und einen menschlichen Reviewer für den Pilot konfigurieren.
4. OPENAI_API_KEY als Actions-Secret für ein separates Projekt einrichten, Abrechnung und Limits prüfen. GitHub-hosted Ubuntu-Runner verwenden. Die OpenAI Action läuft maximal 20 Minuten pro Worker-Job. Das ist keine garantierte Kostengrenze. Keine Produktionsdaten oder vertraulichen Texte in Issues und Artefakte aufnehmen.
5. Nur nach erfolgreicher Prüfung DS_DISPATCH_ENABLED als Repository-Variable auf `true` setzen. Fehlt die Variable, meldet der Start nur den deaktivierten Pilotbetrieb. Keine Schreibrechte an die Modellumgebung übergeben.

## Bedienung

Nach Übernahme auf main kann nur das Konto dsactivi-2 auf einem offenen Issue dieser beiden Repos starten. Pro Auftrag einen exakten Befehl als neuen Kommentar senden. Kein Start über PR-Kommentare, Erwähnungen oder Bearbeiten eines alten Kommentars.

| Eingabe | Wirkung |
|---|---|
| `/ds start` oder Label `agent:ready` | Einmaliger Auftrag für das Repo des Issues |
| `/ds status` | Aktuelle Steuerlabels und Link zum Statuslauf |
| `/ds stop` oder Label `agent:stop` | Sperrt neue Starts und die nächste Veröffentlichungskontrolle |

Eine bereits laufende Anfrage kann weiterhin Kosten verursachen. Bei sofortigem Stopp zusätzlich den Lauf in Actions abbrechen und prüfen, ob ein Branch oder Draft bereits angelegt wurde. Für einen globalen Stopp DS_DISPATCH_ENABLED deaktivieren und laufende Jobs abbrechen. Nach Abbruch verbleibende Reservierungen erst nach Kontrolle manuell entfernen.

Für den ersten Versuch ein Issue mit der Anforderung „Lege docs/pilot.md mit genau einer Zeile Pilot an“ erstellen. Erst Status prüfen, dann starten. Ein zweiter Start darf keinen zweiten Draft erzeugen. Die Annahme des Auftrags, ein Draft mit verlinktem Issue, die PR-Prüfungen und der weiterhin gesperrte Merge sind getrennt zu kontrollieren. Den Pilot-PR nicht automatisch übernehmen.

## Umfang und Grenzen

- Die native GitHub-Abhängigkeit, Sperrlabels, geänderter Auftrag, abweichender Hauptbranch, Prioritätskonflikte und vorhandene Arbeitsbranches werden geprüft. Kein automatischer Start nach Entsperrung. Für einen neuen Versuch nach Klärung human-required und Sperrlabels entfernen und neu autorisieren.
- Pro Issue serialisiert GitHub Starts. Der dauerhaft sichtbare Status in-progress reserviert den Auftrag. Zusätzlich wird der Branch agent/issue-N ausschließlich neu angelegt. Nach einem Teilausfall vorhandene Arbeit prüfen und nicht automatisch überschreiben.
- Der Modelljob liefert ein kurzlebiges JSON-Artefakt. Ein frischer Job liest es als Daten, validiert die Pfade nochmals und erzeugt über die GitHub API einen Draft. Keine Ausführung des Kandidaten im Veröffentlichungsjob. Maximal 20 Textdateien und 500.000 Bytes JSON, keine Löschungen, keine Änderungen an Workflows, Steuerlogik oder geschützten Tests. Vor Übernahme den Diff und die tatsächlichen Testergebnisse prüfen.
- Ein Auftrag bearbeitet nur sein eigenes Repository. Für Arbeiten in beiden Repos getrennte freigegebene Issues verwenden. Aufgaben zu CI, Tests und Dispatcher separat manuell prüfen und veröffentlichen. Die automatisierte Warteschlange, KI-Reparatur und Freigabe eines Drafts sind spätere Schritte.
- Die Warnung dangerous-triggers ist nur für den benötigten issue_comment-Trigger lokal ausgenommen. Es wird kein PR-Code geladen. Die Vorprüfung filtert Auslöser und PRs, der fest versionierte Controller prüft den Befehl und den Eigentümer erneut. Keine Nutzereingaben in Shellbefehle interpolieren. Diese Annahmen bei Änderungen am Trigger erneut prüfen.
