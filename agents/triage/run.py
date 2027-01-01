"""Priorisierte Arbeitsliste für freigegebene Issues."""
import json
import subprocess
import sys

STOP = {"blocked", "agent:stop", "human-required"}
BUSY = {"in-progress", "agent:testing", "agent:repair", "agent:review", "agent:approval"}


def priority(issue):
    labels = {label["name"].lower() for label in issue["labels"]}
    values = [n for n in range(4) if labels & {f"p{n}", f"prio:p{n}"}]
    if len(values) > 1:
        raise ValueError("Widersprüchliche Prioritäten")
    return next(iter(values), 4)


def eligible(issue):
    names = {x["name"].lower() for x in issue["labels"]}
    return "agent:ready" in names and not names & (STOP | BUSY)


if __name__ == "__main__":
    data = subprocess.check_output([
        "gh", "api", "--paginate", "--jq", ".[] | @json",
        "repos/{owner}/{repo}/issues?state=open&labels=agent%3Aready&per_page=100",
    ])
    queue = []
    for line in data.splitlines():
        issue = json.loads(line)
        if "pull_request" not in issue and eligible(issue):
            try:
                queue.append((priority(issue), issue["number"], issue["title"]))
            except ValueError as error:
                print(f'#{issue["number"]} {error}', file=sys.stderr)
    for _, number, title in sorted(queue):
        print(f"#{number} {title}")
