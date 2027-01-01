import unittest
from scripts.setup_labels import changes
from agents.triage.run import priority, eligible


def issue(*labels):
    return {"labels": [{"name": name} for name in labels]}


class LabelTests(unittest.TestCase):
    def test_idempotent(self):
        old = [{"name": "external"}, {"name": "prio:p0", "color": "ffffff", "description": "P0"}]
        self.assertEqual(list(changes(old, {"prio:p0": ["FFFFFF", "P0"]})), [])
        self.assertEqual(next(changes(old, {"prio:p0": ["ffffff", "changed"]}))[0], "PATCH")

    def test_legacy(self):
        self.assertLess(priority(issue("P1")), priority(issue("prio:p2")))
        with self.assertRaises(ValueError):
            priority(issue("P0", "prio:p3"))

    def test_stop(self):
        for label in ("agent:stop", "blocked", "human-required", "in-progress"):
            self.assertFalse(eligible(issue("agent:ready", "prio:p0", label)))
