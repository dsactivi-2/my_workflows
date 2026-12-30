import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("recovery", Path(__file__).resolve().parents[1]/"repo-kit/recover_pr.py")
recovery = importlib.util.module_from_spec(spec)
spec.loader.exec_module(recovery)


class Recovery(unittest.TestCase):
    def requests(self, attempt, mode, head="abc"):
        repo = "owner/example"
        run = {"id": 7, "run_attempt": attempt, "event": "pull_request", "conclusion": "failure",
               "head_repository": {"full_name": repo}, "head_sha": "abc", "pull_requests": [{"number": 8}],
               "html_url": "https://example.invalid/7"}
        pr = {"number": 8, "state": "open", "base": {"ref": "main"},
              "head": {"repo": {"full_name": repo}, "ref": "fix", "sha": head}}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"event.json"
            path.write_text(json.dumps({"workflow_run": run}))
            with patch.dict("os.environ", {"GITHUB_EVENT_PATH": str(path), "GITHUB_REPOSITORY": repo,
                            "FAILURE_POLICY": mode, "PR_REPAIR_TOKEN": ""}), patch.object(recovery, "api", return_value=pr) as api:
                recovery.main()
                return api.call_args_list

    def test_reruns_once(self):
        self.assertTrue(self.requests(1,"repair-close")[-1].args[0].endswith("rerun-failed-jobs"))

    def test_closes_only_in_close_mode(self):
        self.assertEqual(self.requests(2,"repair-close")[-1].args[1], {"state":"closed"})
        self.assertTrue(self.requests(2,"repair-open")[-1].args[0].endswith("/comments"))

    def test_new_head_is_left_alone(self):
        self.assertEqual(len(self.requests(2,"repair-close","new")),1)
