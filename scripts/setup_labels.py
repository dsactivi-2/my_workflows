"""Abgleich der verwalteten Labels mit GitHub. Fremde Labels bleiben erhalten."""
import argparse
import json
from pathlib import Path
import subprocess
from urllib.parse import quote


def changes(existing, desired):
    current = {v["name"].lower(): v for v in existing}
    for name, (color, description) in desired.items():
        old = current.get(name)
        if not old or old["color"].lower() != color.lower() or old["description"] != description:
            yield ("PATCH" if old else "POST", name, color, description)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    path = f"repos/{args.repo}/labels"
    raw = subprocess.check_output(["gh", "api", path+"?per_page=100", "--paginate", "--jq", ".[] | @json"])
    existing = [json.loads(line) for line in raw.splitlines()]
    config = Path(__file__).resolve().parents[1] / "config/labels.yml"
    for method, name, color, description in changes(existing, json.loads(config.read_text())["labels"]):
        print(method, name, flush=True)
        if args.apply:
            url = path + "/" + quote(name, safe="") if method == "PATCH" else path
            payload = {"color": color, "description": description}
            if method == "POST":
                payload["name"] = name
            subprocess.run(["gh", "api", url, "-X", method, "--input", "-", "--silent"],
                           input=json.dumps(payload).encode(), check=True)


if __name__ == "__main__":
    main()
