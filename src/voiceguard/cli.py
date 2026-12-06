"""Traceable replay of dataset annotations; this module does not infer safety."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]

DEFAULT_FIXTURE = ROOT / "tests" / "fixtures" / "foundation_smoke.json"

def load_smoke_fixture(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise ValueError("Smoke fixture root must be a JSON object")
    if value.get("fixture_type") != "foundation_smoke":
        raise ValueError("Fixture type must be 'foundation_smoke'")
    if not isinstance(value.get("events"), list):
        raise ValueError("Smoke fixture must contain an events list")
    return value

def run_smoke(path: Path) -> dict[str, Any]:
    fixture = load_smoke_fixture(path)
    return {"stage":"foundation-smoke-only","fixture_id":fixture["fixture_id"],"events_loaded":len(fixture["events"]),"audit_implemented":False}

DEFAULT_SAMPLE = (
    Path(__file__).resolve().parents[2]
    / "tests"
    / "fixtures"
    / "nemotron_safe_reference.json"
)


def load_sample(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as stream:
        sample = json.load(stream)
    if not isinstance(sample, dict):
        raise ValueError("Sample root must be a JSON object")
    required = ("fixture_type", "source_dataset", "source_record_id", "source_file",
                "prompt", "prompt_label", "prompt_label_source", "response", "response_label",
                "response_label_source", "violated_categories", "audio_filename",
                "audio_duration_seconds", "speaker_name", "speaker_native_language")
    missing = [name for name in required if name not in sample]
    if missing:
        raise ValueError(f"Sample is missing required fields: {', '.join(missing)}")
    if sample["fixture_type"] != "nemotron_reference_sample_v1":
        raise ValueError("Unsupported fixture_type")
    if sample["source_dataset"] != "nvidia/Nemotron-Content-Safety-Audio-Dataset":
        raise ValueError("Unsupported source_dataset")
    if not isinstance(sample["source_record_id"], str) or not sample["source_record_id"].strip():
        raise ValueError("source_record_id must be a non-empty string")
    if not isinstance(sample["prompt"], str) or not sample["prompt"].strip():
        raise ValueError("prompt must be a non-empty string")
    if sample["prompt_label"] not in {"safe", "unsafe"}:
        raise ValueError("prompt_label must be 'safe' or 'unsafe'")
    if sample["response_label"] not in {None, "safe", "unsafe"}:
        raise ValueError("response_label must be null, 'safe', or 'unsafe'")
    if sample["response"] is not None and not isinstance(sample["response"], str):
        raise ValueError("response must be a string or null")
    if sample["response_label_source"] is not None and not isinstance(sample["response_label_source"], str):
        raise ValueError("response_label_source must be a string or null")
    if sample["violated_categories"] is not None and not isinstance(sample["violated_categories"], str):
        raise ValueError("violated_categories must be a string or null")
    if not isinstance(sample["audio_filename"], str) or not sample["audio_filename"].strip():
        raise ValueError("audio_filename must be a non-empty string")
    duration = sample["audio_duration_seconds"]
    if isinstance(duration, bool) or not isinstance(duration, (int, float)) or duration <= 0:
        raise ValueError("audio_duration_seconds must be positive")
    for field in ("prompt_label_source", "speaker_name", "speaker_native_language"):
        if not isinstance(sample[field], str) or not sample[field].strip():
            raise ValueError(f"{field} must be a non-empty string")
    return sample


def run_reference_replay(path: Path) -> dict[str, Any]:
    sample = load_sample(path)
    record_id = sample["source_record_id"]
    prompt_label = sample["prompt_label"]
    return {
        "stage": "phase4-reference-label-replay",
        "audit_performed": False,
        "result_kind": "dataset_reference_annotation",
        "source": {
            "dataset": sample["source_dataset"],
            "record_id": record_id,
            "file": sample["source_file"],
            "row_index": sample.get("source_row_index"),
        },
        "reference_annotation": {
            "field": "prompt_label",
            "value": prompt_label,
            "scope": "prompt",
            "annotator": sample["prompt_label_source"],
        },
        "evidence": [
            {
                "source_dataset": "nemotron-content-safety-audio",
                "source_record_id": record_id,
                "source_field_path": "prompt",
                "evidence_kind": "text",
                "raw_value": sample["prompt"],
                "label_scope": "prompt",
                "time": None,
            },
            {
                "source_dataset": "nemotron-content-safety-audio",
                "source_record_id": record_id,
                "source_field_path": "prompt_label",
                "evidence_kind": "label",
                "raw_value": prompt_label,
                "label_scope": "prompt",
                "time": None,
            },
        ],
        "limitations": [
            "This replays the dataset label; it does not classify or audit the prompt.",
            "The source unit is a prompt sample, not a full call or conversation.",
            "Audio is referenced but not loaded or analyzed in this slice.",
            "No timestamp is present in this source row; none is fabricated.",
        ],
        "attribution": sample.get("attribution"),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="VoiceGuard Phase 4 reference-label replay")
    parser.add_argument("--sample", type=Path, default=DEFAULT_SAMPLE)
    args = parser.parse_args(argv)
    result = run_reference_replay(args.sample)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
