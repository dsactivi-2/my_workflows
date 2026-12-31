import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class WorkflowSelection(unittest.TestCase):
    def test_only_workflows_and_actions_are_checked(self):
        script = Path(__file__).resolve().parents[1] / "scripts/validate_automation.py"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workflow = ".github/workflows/ci.yml"
            template = "lint.yml"
            action = "examples/action.yml"
            paths = [workflow, template, action, ".pre-commit-config.yaml", "examples/config.yml"]
            for name in paths:
                path = root / name
                path.parent.mkdir(exist_ok=True, parents=True)
                path.touch()
            (root / "scripts").mkdir()
            (root / "scripts/workflow-templates.txt").write_text(template + "\n")
            subprocess.run(["git", "init", "-q", root], check=True)
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            code = """import runpy, sys
main = runpy.run_path(sys.argv[1])['main']
main.__globals__['check'] = lambda cmd, paths: print([str(p) for p in paths])
main()"""
            output = subprocess.check_output([sys.executable, "-c", code, script], cwd=root, text=True)
            self.assertIn(workflow, output)
            self.assertIn(template, output)
            self.assertIn(action, output)
            self.assertNotIn(".pre-commit", output)
            self.assertNotIn("examples/config.yml", output)

            subprocess.run(["git", "rm", "--cached", "scripts/workflow-templates.txt"], cwd=root, check=True)
            result = subprocess.run([sys.executable, script], cwd=root, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Workflow-Vorlagenliste fehlt im Git-Index", result.stderr)
