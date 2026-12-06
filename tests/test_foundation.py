import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from voiceguard.cli import DEFAULT_FIXTURE, load_smoke_fixture, run_smoke


class FoundationSmokeTests(unittest.TestCase):
    def test_checked_in_fixture_loads(self):
        fixture = load_smoke_fixture(DEFAULT_FIXTURE)
        self.assertEqual(fixture["fixture_id"], "synthetic-foundation-001")
        self.assertEqual(len(fixture["events"]), 2)

    def test_smoke_result_does_not_claim_an_audit(self):
        result = run_smoke(DEFAULT_FIXTURE)
        self.assertEqual(result["stage"], "foundation-smoke-only")
        self.assertFalse(result["audit_implemented"])

    def test_wrong_fixture_type_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "wrong.json"
            path.write_text(json.dumps({"fixture_type": "call", "events": []}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Fixture type"):
                load_smoke_fixture(path)

    def test_missing_events_list_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "missing-events.json"
            path.write_text(json.dumps({"fixture_type": "foundation_smoke"}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "events list"):
                load_smoke_fixture(path)


if __name__ == "__main__":
    unittest.main()
