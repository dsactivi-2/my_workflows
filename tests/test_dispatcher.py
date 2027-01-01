import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from agents.dispatcher import dispatch as d


class Dispatcher(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        env = patch.dict(os.environ, GITHUB_TRIGGERING_ACTOR=d.OWNER,
                         GITHUB_REPOSITORY=d.OWNER+"/my_workflows", GITHUB_REF="refs/heads/main",
                         GITHUB_SHA="base", DS_ENABLED="true", GITHUB_RUN_ID="123",
                         GITHUB_OUTPUT=str(self.root/"out"), RUNNER_TEMP=tmp.name)
        env.start()
        self.addCleanup(env.stop)
        self.event = {"sender": {"login": d.OWNER}, "action": "created",
                      "comment": {"user": {"login": d.OWNER}, "body": "/ds start"},
                      "issue": {"title": "Test", "number": 42, "body": "Ändere die Dokumentation"}}
        self.task = d.Task(self.event)
        self.names = set()
        self.writes = []
        self.deps = []
        self.branch = None
        mock = patch.object(d, "api", self.github)
        mock.start()
        self.addCleanup(mock.stop)

    def github(self, path, method="GET", data=None, missing=False):
        if method == "GET":
            if path == "issues/42":
                return dict(self.event["issue"], state="open", labels=[{"name": n} for n in self.names])
            if "blocked_by" in path:
                return self.deps
            if path.startswith("git/ref/"):
                return self.branch
            if path.startswith("pulls?"):
                return []
            if path.startswith("git/trees/"):
                return {"tree": [], "truncated": False}
            if path == "git/commits/base":
                return {"tree": {"sha": "tree"}}
            if path == "commits/main":
                return {"sha": "base"}
            self.fail(path)
        self.writes.append(path)
        if path.endswith("/labels"):
            self.names.update(data["labels"])
        if method == "DELETE":
            self.names.discard(path.split("/")[-1])
        if path == "git/refs":
            self.assertEqual(data["ref"], "refs/heads/agent/issue-42")
            self.branch = data
        if path == "pulls":
            self.assertTrue(data["draft"])
        return {"number": 55, "sha": "new"}

    def test_command(self):
        self.assertEqual(d.command(self.event), "start")
        self.event["comment"]["body"] = "Text /ds start"
        self.assertIsNone(d.command(self.event))
        self.event.update(action="labeled", label={"name": "agent:ready"})
        self.assertEqual(d.command(self.event), "start")
        self.event["sender"]["login"] = "outsider"
        self.assertIsNone(d.command(self.event))

    def test_blockers_and_stop(self):
        self.deps = [{"state": "open"}]
        self.task.start()
        self.assertNotIn("in-progress", self.names)
        self.deps = [{"state": "closed", "state_reason": "completed"}]
        self.task.start()
        self.task.control("stop")
        with self.assertRaises(ValueError):
            self.task.check(True)

    def test_single_publication(self):
        self.task.start()
        self.task.start()
        self.assertEqual(self.writes.count("issues/42/labels"), 1)
        (self.root/"candidate").mkdir()
        (self.root/"candidate/changes.json").write_text(json.dumps({"docs/test.md": "Test"}))
        self.task.publish()
        with self.assertRaises(ValueError):
            self.task.publish()
        self.assertEqual(self.writes.count("pulls"), 1)

    def test_reject(self):
        for path in (".github/workflows/a.yml", "src/../oops.py", "agents/dispatcher/tool.py",
                     "src/.env.py", "scripts/setup_labels.py", "docs/AGENTS.md", "tests/test.py"):
            with self.assertRaises(ValueError):
                d.validate({path: "x"})

    def test_disabled_and_status(self):
        with patch.dict(os.environ, DS_ENABLED="false"):
            self.task.start()
            self.task.control("status")
        self.assertEqual(self.writes, ["issues/42/comments"] * 2)

    def test_changed_issue_and_pr_event(self):
        self.event["issue"]["pull_request"] = {}
        self.assertIsNone(d.command(self.event))
        with patch.object(d, "api", return_value=dict(title="changed", body="", state="open", labels=[])):
            with self.assertRaisesRegex(ValueError, "Auftrag"):
                self.task.check()

    def test_failure_requires_human(self):
        self.task.start()
        self.task.finish()
        self.assertEqual(self.names, {"human-required"})
        self.task.start()
        self.assertNotIn("in-progress", self.names)

    def test_template_and_guard(self):
        root = Path(__file__).resolve().parents[1]
        text = (root / ".github/workflows/ai-dispatcher.yml").read_text()
        self.assertEqual(text, (root / "repo-kit/ai-dispatcher.yml").read_text())
        self.assertIn("!github.event.issue.pull_request", text)
        self.assertIn("github.actor == 'dsactivi-2'", text)
        worker = text.split("  worker:\n")[1].split("  publish:\n")[0]
        self.assertNotIn(": write", worker)
        self.assertNotIn("PRIVATE_KEY", worker)
        self.assertNotIn("pull_request.head", text)
