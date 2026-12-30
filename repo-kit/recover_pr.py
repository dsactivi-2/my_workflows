"""Handle only failed, current, same-repository PR revisions without executing PR code."""
import base64
import json
import os
import subprocess
from pathlib import Path
from urllib.parse import quote


def api(path, data=None, method=None, token=None):
    args = ["gh", "api", path]
    if method:
        args += ["--method", method]
    if data is not None:
        args += ["--input", "-"]
    env = os.environ.copy()
    if token:
        env["GH_TOKEN"] = token
    output = subprocess.check_output(args, input=json.dumps(data).encode() if data is not None else None, env=env)
    return json.loads(output) if output.strip() else None


def main():
    run = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())["workflow_run"]
    repo = os.environ["GITHUB_REPOSITORY"]
    mode = os.getenv("FAILURE_POLICY") or "repair-open"
    if mode not in {"repair-open", "repair-close"}:
        raise ValueError("Unbekannte PR_FAILURE_POLICY")
    if run["event"] != "pull_request" or run["conclusion"] != "failure" or run["head_repository"]["full_name"] != repo:
        print("Ereignis außerhalb des eigenen PR-Workflows.")
        return
    prs = run["pull_requests"]
    if len(prs) != 1:
        print("Keine eindeutige Zuordnung zu einem PR.")
        return
    root = "repos/" + repo
    pr_url = f"{root}/pulls/{prs[0]['number']}"
    sha = run["head_sha"]

    def current():
        p = api(pr_url)
        return p if (p["state"] == "open" and p["base"]["ref"] == "main"
                     and p["head"]["repo"]["full_name"] == repo and p["head"]["sha"] == sha
                     and p["head"]["ref"] != p["base"]["ref"]) else None

    pr = current()
    if not pr:
        print("PR geschlossen oder bereits auf einem anderen Stand.")
        return
    token = os.getenv("PR_REPAIR_TOKEN")
    if run["run_attempt"] == 1:
        changes = []
        if token and pr["changed_files"] <= 100:
            files = api(pr_url + "/files?per_page=100")
            for item in files:
                path = item["filename"]
                if item["status"] == "removed" or not path.endswith(".py") or path.startswith(".github/"):
                    continue
                blob = api(f"{root}/contents/{quote(path)}?ref={sha}")
                if blob["type"] != "file" or blob["size"] > 500000 or blob.get("encoding") != "base64":
                    continue
                source = base64.b64decode(blob["content"])
                formatted = subprocess.run([os.environ["RUFF"], "format", "--isolated", "--target-version", "py313", "-"],
                                           input=source, capture_output=True)
                if formatted.returncode == 0 and formatted.stdout != source:
                    changes.append({"path": path, "contents": base64.b64encode(formatted.stdout).decode()})
        if changes:
            mutation = """mutation($input:CreateCommitOnBranchInput!) {
              createCommitOnBranch(input:$input){commit{oid}}
            }"""
            api("graphql", {"query": mutation, "variables": {"input": {
                "branch": {"repositoryNameWithOwner": repo, "branchName": pr["head"]["ref"]},
                "expectedHeadOid": sha, "message": {"headline": "style: Python-Format automatisch korrigieren"},
                "fileChanges": {"additions": changes}}}}, token=token)
            print("Formatkorrektur veröffentlicht. Der neue Commit löst die PR-Prüfung aus.")
            return
        if current():
            api(f"{root}/actions/runs/{run['id']}/rerun-failed-jobs", method="POST")
            print("Fehlgeschlagene Jobs einmal neu gestartet.")
        return
    if not current():
        return
    body = f"Projektprüfung für {sha[:12]} erneut fehlgeschlagen. Details: {run['html_url']}"
    api(f"{root}/issues/{pr['number']}/comments", {"body": body})
    if mode == "repair-close" and current():
        api(pr_url, {"state": "closed"}, method="PATCH")
        print("PR nach wiederholtem Fehler geschlossen.")
    else:
        print("PR bleibt zur Prüfung offen.")


if __name__ == "__main__":
    main()
