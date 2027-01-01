"""Trusted control plane. Run from a pinned hub checkout, never from the candidate tree."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import quote
from urllib.error import HTTPError
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from agents.triage.run import STOP, BUSY, priority

ENV = os.environ
OWNER = "dsactivi-2"
REPOS = {f"{OWNER}/my_workflows", f"{OWNER}/DS-Scripts"}


def api(path, method="GET", data=None, missing=False):
    req = Request("https://api.github.com/repos/" + ENV["GITHUB_REPOSITORY"] + "/" + path,
                  method=method, headers={"Authorization": "Bearer " + ENV["GH_TOKEN"],
                                          "Content-Type": "application/json"},
                  data=json.dumps(data).encode() if data is not None else None)
    try:
        with urlopen(req, timeout=25) as response:
            body = response.read()
            return json.loads(body) if body else None
    except HTTPError as exc:
        if missing and exc.code == 404:
            return None
        raise


def command(event):
    if (event["sender"]["login"] != OWNER or ENV["GITHUB_TRIGGERING_ACTOR"] != OWNER
            or ENV["GITHUB_REPOSITORY"] not in REPOS or ENV["GITHUB_REF"] != "refs/heads/main"
            or "pull_request" in event["issue"]):
        return None
    if event["action"] == "labeled":
        return {"agent:ready": "start", "agent:stop": "stop"}.get(event["label"]["name"])
    if event["action"] == "created" and event["comment"]["user"]["login"] == OWNER:
        match = re.fullmatch(r"/ds (start|stop|status)", event["comment"]["body"].strip())
        return match[1] if match else None


def snapshot(issue):
    content = json.dumps([issue["title"], issue["body"]]).encode()
    return hashlib.sha256(content).hexdigest()


def output(**fields):
    with open(ENV["GITHUB_OUTPUT"], "a") as stream:
        for name, value in fields.items():
            print(f"{name}={value}", file=stream)


def validate(files):
    if not isinstance(files, dict) or not 1 <= len(files) <= 20:
        raise ValueError("Keine Änderungen oder mehr als 20 Dateien")
    for path, content in files.items():
        if (not re.fullmatch(r"(docs|src|userscripts|automation|agents|scripts)/[a-zA-Z0-9_./-]+\.(md|py|js|ts|sh)", path)
                or any(not part or part.startswith(".") or part.lower() in
                       {"tests", "dispatcher", "coder", "triage", "review", "test", "node_modules"}
                       for part in path.split("/"))
                or Path(path).name.lower() in {"agents.md", "claude.md", "security.md", "policy.md",
                    "setup_labels.py", "validate_automation.py", "sync_repo.py"}
                or not isinstance(content, str) or "\x00" in content):
            raise ValueError("Nicht freigegebener Pfad oder Dateityp")
    if len(json.dumps(files).encode()) > 500000:
        raise ValueError("Änderung zu groß")


def bundle():
    # Only regular UTF-8 files. No .git access in the publishing job.
    def git(*args):
        return subprocess.check_output(["git", *args]).decode().split("\0")[:-1]
    paths = git("diff", "--no-renames", "--name-only", "-z", ENV["GITHUB_SHA"])
    paths += git("ls-files", "-z", "--others", "--exclude-standard")
    files = {}
    for name in set(paths):
        path = Path(name)
        if (not path.is_file() or path.resolve() != Path.cwd() / path
                or path.stat().st_size > 500000):
            raise ValueError("Nur reguläre Textdateien erlaubt")
        files[name] = path.read_bytes().decode()
    validate(files)
    Path(ENV["RUNNER_TEMP"], "changes.json").write_text(json.dumps(files))


class Task:
    def __init__(self, event):
        self.event = event
        n = int(event["issue"]["number"])
        self.number = n
        self.path = f"issues/{n}"
        self.branch = f"agent/issue-{n}"
        self.link = f"https://github.com/{ENV['GITHUB_REPOSITORY']}/actions/runs/{ENV['GITHUB_RUN_ID']}"

    def note(self, text):
        api(self.path + "/comments", "POST", {"body": f"{text}\n\n[Actions-Lauf]({self.link})"})

    def add(self, name):
        api(self.path + "/labels", "POST", {"labels": [name]})

    def remove(self, name):
        api(self.path + "/labels/" + quote(name, safe=""), "DELETE", missing=True)

    def check(self, claimed=False):
        issue = api(self.path)
        names = {item["name"].lower() for item in issue["labels"]}
        if issue["state"] != "open" or "pull_request" in issue or names & STOP:
            raise ValueError("Geschlossen oder gesperrt")
        if snapshot(issue) != snapshot(self.event["issue"]):
            raise ValueError("Auftrag seit Freigabe geändert")
        if names & BUSY != ({"in-progress"} if claimed else set()):
            raise ValueError("Abweichender Bearbeitungsstatus")
        if self.event["action"] == "labeled" and not claimed and "agent:ready" not in names:
            raise ValueError("Freigabe entfernt")
        priority(issue)
        summary = issue.get("issue_dependencies_summary", {})
        deps = api(self.path + "/dependencies/blocked_by?per_page=100")
        if (summary.get("blocked_by", 0) > 0 or len(deps) >= 100
                or summary.get("total_blocked_by", len(deps)) > len(deps)
                or any(item.get("state") != "closed" or item.get("state_reason") == "not_planned" for item in deps)):
            raise ValueError("Offene oder nicht verifizierbare Abhängigkeiten")
        if api("commits/main")["sha"] != ENV["GITHUB_SHA"]:
            raise ValueError("Hauptbranch hat sich geändert")
        if api("pulls?state=open&head=" + OWNER + ":" + self.branch):
            raise ValueError("PR vorhanden")
        if api("git/ref/heads/" + self.branch, missing=True):
            raise ValueError("Branch vorhanden")
        return issue

    def start(self):
        if ENV.get("GITHUB_RUN_ATTEMPT", "1") != "1":
            raise ValueError("Erneute Freigabe per neuem Befehl erforderlich")
        if ENV.get("DS_ENABLED") != "true":
            self.note("Pilot deaktiviert. Branch-Schutz und Agentenzugang zuerst einrichten.")
            return
        try:
            self.check()
        except ValueError as error:
            self.note(f"Start abgelehnt. {error}")
            return
        self.add("in-progress")
        output(claimed="yes")
        self.remove("agent:ready")
        self.remove("agent:planning")
        self.note("Codex übernimmt die Aufgabe. Mit `/ds stop` Veröffentlichung sperren.")

    def publish(self):
        path = Path(ENV["RUNNER_TEMP"], "candidate", "changes.json")
        if path.is_symlink() or path.stat().st_size > 500000:
            raise ValueError("Ungültiges Artefakt")
        files = json.loads(path.read_text())
        validate(files)
        self.check(True)
        base = ENV["GITHUB_SHA"]
        tree = api("git/commits/" + base)["tree"]["sha"]
        tree_data = api("git/trees/" + tree + "?recursive=1")
        if tree_data["truncated"]:
            raise ValueError("Unvollständiger Dateibaum")
        modes = {item["path"]: item["mode"] for item in tree_data["tree"]}
        entries = []
        for name, content in files.items():
            mode = modes.get(name, "100644")
            if mode not in {"100755", "100644"} or any(
                    modes.get(str(d), "040000") != "040000" for d in Path(name).parents):
                raise ValueError("Kein reguläres Ziel")
            entries.append({"path": name, "content": content, "mode": mode, "type": "blob"})
        new = api("git/trees", "POST", {"base_tree": tree, "tree": entries})
        if new["sha"] == tree:
            raise ValueError("Leerer Diff")
        commit = api("git/commits", "POST", {"parents": [base], "tree": new["sha"],
                     "message": f"feat: Umsetzung für Issue #{self.number}"})
        self.check(True)
        # Atomic create, never update an existing ref.
        api("git/refs", "POST", {"ref": "refs/heads/" + self.branch, "sha": commit["sha"]})
        pr = api("pulls", "POST", {"base": "main", "head": self.branch, "draft": True,
                 "title": f"Codex · Issue #{self.number}", "body": f"Closes #{self.number}\n\n{self.link}"})
        output(pr=int(pr["number"]))

    def control(self, cmd):
        if cmd == "start":
            self.start()
        elif cmd == "stop":
            self.add("agent:stop")
            self.remove("agent:ready")
            self.note("Stopp gesetzt. Bereits laufende Modellaufrufe ggf. in Actions abbrechen.")
        elif cmd == "status":
            issue = api(self.path)
            names = {x["name"] for x in issue["labels"]}
            self.note("Status · " + (", ".join(sorted(names & (BUSY | STOP | {"agent:ready"}))) or "offen"))

    def finish(self):
        pr = ENV.get("PR_NUMBER", "")
        self.add("agent:testing" if pr else "human-required")
        self.remove("in-progress")
        self.note(f"Draft-PR #{int(pr)} angelegt. Bitte Checks prüfen." if pr else
                  "Keine bestätigte Veröffentlichung. Bitte Lauf und vorhandenen Branch prüfen.")


def main():
    if sys.argv[1] == "bundle":
        return bundle()
    event = json.loads(Path(ENV["GITHUB_EVENT_PATH"]).read_text())
    cmd = command(event)
    if not cmd:
        return
    task = Task(event)
    if sys.argv[1] == "control":
        task.control(cmd)
    elif cmd == "start":
        if sys.argv[1] == "prompt":
            issue = task.check(True)
            Path(ENV["RUNNER_TEMP"], "task.md").write_text(
                Path(__file__).with_name("prompt.md").read_text() + json.dumps(
                    {"title": issue["title"], "body": issue["body"]}))
        elif sys.argv[1] == "publish":
            task.publish()
        elif sys.argv[1] == "finish":
            task.finish()


if __name__ == "__main__":
    main()
