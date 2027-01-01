# Arbeitsregeln für den Workflow-Hub

Jeden Agenten separat unter agents/ pflegen. Änderungen an öffentlichen Eingaben, Berechtigungen und Versionsreferenzen mit dem HUB.md abgleichen. Veröffentlichte Tags erhalten.

## Projektprüfung

Vor dem Merge `bash plugins/ds-workflows/scripts/check.sh` ausführen. Voraussetzungen und Plugin-Bedienung stehen in [Projektprüfung](docs/projektpruefung.md). Bestehende Versionsarchive erhalten.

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
