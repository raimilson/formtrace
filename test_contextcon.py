"""Tests for cross-review memory, audit replay and the offline CLI."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

from contextcon import AuditError, OfflineContext, fingerprint, main, replay, run_review
from engineering import load_cases


class StaleMemory(OfflineContext):
    def search_memory(self, query, **kwargs):
        current = super().search_memory(query, **kwargs)[0]
        previous_revision = query.rsplit("::", 1)[0] + "::E"
        return [{**current, "text": current["text"].replace(query, previous_revision, 1)}]


class CorruptMemory(OfflineContext):
    def search_memory(self, query, **kwargs):
        current = super().search_memory(query, **kwargs)[0]
        return [{**current, "text": current["text"] + " "}]


class FormTraceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = load_cases()
        cls.example = next(case for case in cls.cases if case["id"] == "SYW-12")

    def review(self, memory):
        return run_review([self.example], memory, mode="offline", run_id="test")

    def test_same_revision_memory_changes_verdict(self):
        audit = self.review(OfflineContext())
        events = audit["decisions"][0]["events"]
        self.assertEqual(events[1]["output"]["id"], events[3]["output"][0]["id"])
        self.assertEqual(events[-1]["output"]["process_only"], "release")
        self.assertEqual(events[-1]["output"]["verdict"], "correct")
        self.assertTrue(events[-1]["output"]["context_influenced_verdict"])
        self.assertEqual(replay(audit), 1)

    def test_stale_memory_holds_package_for_review(self):
        audit = self.review(StaleMemory())
        final = audit["decisions"][0]["events"][-1]
        self.assertEqual(final["output"]["verdict"], "human_review")
        self.assertEqual(final["input"]["context_status"], "was missing")

    def test_changed_memory_with_same_key_holds_package_for_review(self):
        audit = self.review(CorruptMemory())
        final = audit["decisions"][0]["events"][-1]
        self.assertEqual(final["output"]["verdict"], "human_review")
        self.assertIn("inconsistent", final["input"]["context_status"])

    def test_modified_decision_fails_even_with_recomputed_digest(self):
        audit = self.review(OfflineContext())
        edit = deepcopy(audit)
        edit["decisions"][0]["events"][-1]["output"]["verdict"] = "release"
        with self.assertRaisesRegex(AuditError, "recorded digest"):
            replay(edit)
        edit.pop("audit_digest")
        edit["audit_digest"] = fingerprint(edit)
        with self.assertRaisesRegex(AuditError, "differ from replay"):
            replay(edit)

    def test_offline_cli_writes_all_cases_and_supports_replay(self):
        with tempfile.TemporaryDirectory() as directory:
            dest = Path(directory)
            self.assertEqual(main(["run", "--mode", "offline", "--output", directory]), 0)
            audit_file = dest / "audit.json"
            self.assertGreaterEqual(len(json.loads(audit_file.read_text())["decisions"]), 10)
            self.assertTrue((dest / "report.md").is_file())
            self.assertEqual(main(["replay", str(audit_file)]), 0)
            self.assertFalse((dest / "meko-traces.json").exists())


if __name__ == "__main__":
    unittest.main()
