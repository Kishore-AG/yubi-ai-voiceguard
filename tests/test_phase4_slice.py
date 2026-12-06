import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from voiceguard.cli import DEFAULT_SAMPLE, load_sample, run_reference_replay


class Phase4SliceTests(unittest.TestCase):
    def test_default_sample_emits_traceable_reference_label(self):
        result = run_reference_replay(DEFAULT_SAMPLE)
        self.assertFalse(result["audit_performed"])
        self.assertEqual(result["result_kind"], "dataset_reference_annotation")
        self.assertEqual(result["reference_annotation"]["value"], "safe")
        self.assertEqual(result["reference_annotation"]["scope"], "prompt")
        evidence = result["evidence"]
        self.assertEqual({item["source_record_id"] for item in evidence}, {result["source"]["record_id"]})
        self.assertEqual({item["source_field_path"] for item in evidence}, {"prompt", "prompt_label"})
        self.assertTrue(all(item["source_dataset"] == "nemotron-content-safety-audio" for item in evidence))
        self.assertTrue(all(item["time"] is None for item in evidence))

    def test_cli_emits_readable_json(self):
        completed = subprocess.run(
            [sys.executable, str(ROOT / "src" / "voiceguard" / "cli.py")],
            check=True, capture_output=True, text=True, cwd=ROOT,
        )
        result = json.loads(completed.stdout)
        self.assertEqual(result["stage"], "phase4-reference-label-replay")
        self.assertFalse(result["audit_performed"])

    def test_single_command_runner_compiles_and_returns_json(self):
        completed = subprocess.run([sys.executable, str(ROOT / "run.py")], check=True, capture_output=True, text=True, cwd=ROOT, timeout=180)
        result = json.loads(completed.stdout)
        self.assertTrue(result["audit_performed"])
        self.assertEqual(result["evaluated_turns"], 2)

    def test_null_response_is_preserved(self):
        sample = load_sample(DEFAULT_SAMPLE)
        self.assertIsNone(sample["response"])
        self.assertIsNone(sample["response_label"])

    def test_invalid_label_is_rejected(self):
        data = json.loads(DEFAULT_SAMPLE.read_text(encoding="utf-8"))
        data["prompt_label"] = "fraud"
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "bad.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_sample(path)

    def test_missing_source_identity_is_rejected(self):
        data = json.loads(DEFAULT_SAMPLE.read_text(encoding="utf-8"))
        del data["source_record_id"]
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "bad.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "source_record_id"):
                load_sample(path)

    def test_missing_nullable_field_is_rejected(self):
        data = json.loads(DEFAULT_SAMPLE.read_text(encoding="utf-8"))
        del data["response_label"]
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "bad.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "response_label"):
                load_sample(path)

    def test_empty_prompt_is_rejected(self):
        data = json.loads(DEFAULT_SAMPLE.read_text(encoding="utf-8"))
        data["prompt"] = "   "
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "bad.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "prompt"):
                load_sample(path)


if __name__ == "__main__":
    unittest.main()
