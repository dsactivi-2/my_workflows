import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class Inventory(unittest.TestCase):
    def test_add_remove_and_preserve_instructions(self):
        source = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ("plugins", ".agents", ".claude-plugin"):
                shutil.copytree(source / name, root / name)
            for name in ("AGENTS.md", "CLAUDE.md"):
                (root / name).write_text("Eigene Anweisung\n")
            live = root / "voice/agents/CLAUDE.md"
            live.parent.mkdir(parents=True)
            live.write_text("Produktionsanweisung")
            (root / "README.md").write_text("Eigene Übersicht")
            (root / "policies").mkdir()
            policy = root / "policies/betrieb.md"
            policy.write_text("Fachliche Regel")
            plugin_policy = next((root / "plugins").iterdir()) / "knowledge/security.md"
            plugin_policy.parent.mkdir(exist_ok=True)
            plugin_policy.write_text("Plugin-Regel")
            # A copied plugin may reuse a real plugin name and manifest layout.
            copied = root / "examples/plugins"
            shutil.copytree(root / "plugins", copied)
            git = ["git", "-C", temp]
            subprocess.run([*git, "init", "-q"], check=True)
            tool = root / "neu.sh"
            tool.write_text("echo fertig\n")
            subprocess.run([*git, "add", "."], check=True)
            cmd = [sys.executable, source / "scripts/sync_repo.py"]
            def run(*args):
                return subprocess.run([*cmd, *args], cwd=root, capture_output=True, text=True)
            self.assertEqual(run("--check").returncode, 1)
            self.assertEqual(run().returncode, 0)
            self.assertEqual(run("--check").returncode, 0)
            docs = [root / "AGENTS.md", root / "CLAUDE.md", *root.glob("plugins/*/skills/*/SKILL.md")]
            for page in docs:
                self.assertIn("neu.sh", page.read_text())
                self.assertEqual(page.read_text().count(f"- `{plugin_policy.relative_to(root)}`"), 1)
            for page in [root / "README.md", policy, *root.glob("plugins/*/agents/*.md")]:
                self.assertIn("neu.sh", page.read_text())
            for nested_skill in copied.glob("*/skills/*/SKILL.md"):
                self.assertNotIn("neu.sh", nested_skill.read_text())
            self.assertNotIn("./examples/plugins", (root / ".agents/plugins/marketplace.json").read_text())
            self.assertEqual(live.read_text(), "Produktionsanweisung")
            self.assertTrue(docs[0].read_text().startswith("Eigene Anweisung\n"))
            tool.unlink()
            self.assertEqual(run().returncode, 0)
            self.assertNotIn("neu.sh", docs[0].read_text())
            docs[0].write_text("<!-- repo-inventar:start -->")
            self.assertNotEqual(run().returncode, 0)
