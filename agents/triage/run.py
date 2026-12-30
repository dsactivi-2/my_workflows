"""Priorisierte Arbeitsliste aus offenen GitHub-Issues mit dem Label agent:ready."""
import json
import subprocess

def priority(issue):
    labels = {label["name"] for label in issue["labels"]}
    return next((n for n in range(4) if f"P{n}" in labels), 4)

if __name__ == "__main__":
    data = subprocess.check_output([
        "gh", "api", "--paginate", "--slurp", "repos/{owner}/{repo}/issues?state=open&labels=agent%3Aready&per_page=100",
    ])
    issues = [i for page in json.loads(data) for i in page if "pull_request" not in i]
    eligible = [i for i in issues if not {"blocked", "in-progress"} & {x["name"] for x in i["labels"]}]
    for issue in sorted(eligible, key=lambda i: (priority(i), i["number"])):
        print(f'#{issue["number"]} {issue["title"]}')
