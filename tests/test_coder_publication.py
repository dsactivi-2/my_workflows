"""Offline-Test des Coder-Einstiegs mit lokalem Git-Remote und simulierten Clients."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "agents/coder/run.sh"


class Publication(unittest.TestCase):
    def test_only_approved_files_are_pushed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "repo"
            remote = root / "remote.git"
            subprocess.run(["git", "init", "--bare", "-q", remote], check=True)
            subprocess.run(["git", "init", "-q", repo], check=True)
            def git(*args):
                return subprocess.check_output(["git", *args], cwd=repo, text=True).strip()
            git("config", "user.name", "Test")
            git("config", "user.email", "test@example.invalid")
            git("commit", "--allow-empty", "-qm", "Start")
            git("remote", "add", "origin", str(remote))
            (root / "gh").write_text('''#!/bin/sh\necho "$*" >> "$GH_TRACE"\nif [ "$2" = view ]; then echo '{"state":"OPEN","labels":[{"name":"agent:ready"}],"title":"Test","body":"Test"}'; fi\n''')
            (root / "codex").write_text("#!/bin/sh\ncat >/dev/null\necho ok > feature.py\necho private > secret.txt\ngit add secret.txt\n")
            for name in ["gh", "codex"]:
                (root / name).chmod(0o755)
            trace = root / "calls"
            env = dict(os.environ, PATH=str(root) + ":" + os.environ["PATH"], GH_TRACE=str(trace))
            subprocess.run(["bash", SCRIPT, "1", "--draft-pr", "feature.py"], cwd=repo, env=env, check=True)
            tree = subprocess.check_output(["git", "--git-dir", remote, "ls-tree", "--name-only", "agent/issue-1"], text=True)
            self.assertEqual(tree.splitlines(), ["feature.py"])
            self.assertIn("--add-label in-progress", trace.read_text())
            self.assertNotIn("--remove-label in-progress", trace.read_text())
            # Issue 2 starts from the original base in its own clean checkout.
            second = root / "second"
            git("worktree", "add", "--detach", str(second), "HEAD^")
            subprocess.run(["bash", SCRIPT, "2"], cwd=second, env=env, check=True)
            refs = git("ls-remote", "--heads", "origin", "refs/heads/agent/issue-2")
            self.assertEqual(refs, "")
            self.assertEqual((second / "feature.py").read_text(), "ok\n")
            self.assertEqual(trace.read_text().count("pr create"), 1)
            self.assertIn("issue edit 2 --remove-label in-progress", trace.read_text())
