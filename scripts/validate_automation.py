"""Prüft eingecheckte Automatisierungen mit den Werkzeugen aus scripts/requirements.txt."""
from pathlib import Path
import subprocess
import sys


def check(command, paths):
    if paths:
        print(f"{command[0]}: {len(paths)} Dateien", flush=True)
        subprocess.run([*command, *paths], check=True)


def main():
    files = [Path(s) for s in subprocess.check_output(["git", "ls-files", "-z"]).decode().split("\0") if s]
    index = Path("scripts/workflow-templates.txt")
    if index not in files:
        sys.exit(f"Workflow-Vorlagenliste fehlt im Git-Index: {index}")
    templates = {Path(line) for line in index.read_text().splitlines() if line}
    missing = templates.difference(files)
    if missing:
        sys.exit(f"Workflow-Vorlagen fehlen im Git-Index: {sorted(map(str, missing))}")
    workflows = [p for p in files if p.suffix in {".yml", ".yaml"}
                 and p.name not in {"action.yml", "action.yaml"}
                 and (p.parent == Path(".github/workflows") or p in templates)]
    actions = [p for p in files if p.name in {"action.yml", "action.yaml"}]
    check(["check-jsonschema", "--builtin-schema", "vendor.github-workflows"], workflows)
    check(["check-jsonschema", "--builtin-schema", "vendor.github-actions"], actions)
    check(["ruff", "check", "--isolated", "--select", "E9,F63,F7,F82", "--"], [p for p in files if p.suffix == ".py"])
    active = [p for p in workflows if p.parts[:2] == (".github", "workflows")]
    check(["zizmor", "--offline"], active + actions)
    templates = [p for p in workflows if p not in active]
    # Also report findings in the inventory of currently inactive workflow templates.
    # --templates-strict turns that report into a release gate for template consumers.
    check(["zizmor", "--offline"] + ([] if "--templates-strict" in sys.argv else ["--no-exit-codes"]), templates)


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Automatisierungsprüfung fehlgeschlagen: {error}")
