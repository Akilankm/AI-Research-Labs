import tempfile
import unittest
from pathlib import Path
from lab import apply, trial, UnknownOutcome, IntentConflict


class TestAgentActions(unittest.TestCase):
    def test_blind_retry_duplicates_after_commit(self):
        self.assertEqual(trial("blind_retry")["duplicate_effects"], 20)

    def test_stop_leaves_unknown_and_missing(self):
        r = trial("stop_on_unknown")
        self.assertEqual((r["unresolved_by_caller"], r["missing_effects"]), (40, 20))
        self.assertEqual(r["duplicate_effects"], 0)

    def test_stable_id_recovers(self):
        self.assertEqual(trial("idempotent"), {
            "intents": 60, "confirmed_by_caller": 60, "unresolved_by_caller": 0,
            "actual_effects": 60, "duplicate_effects": 0, "missing_effects": 0})

    def test_replay_returns_original_receipt(self):
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "test.sqlite"
            with self.assertRaises(UnknownOutcome):
                apply(db, "intent-a", 100, "after_commit")
            self.assertEqual(apply(db, "intent-a", 100), apply(db, "intent-a", 100))

    def test_conflicting_payload_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "test.sqlite"
            apply(db, "intent-a", 100)
            with self.assertRaises(IntentConflict):
                apply(db, "intent-a", 200)

    def test_equal_payload_distinct_intents(self):
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "test.sqlite"
            self.assertNotEqual(apply(db, "intent-a", 100), apply(db, "intent-b", 100))


if __name__ == "__main__":
    unittest.main()
