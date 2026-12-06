# AI VoiceGuard — Yubi Problem 4

Problem 4 asks for continuous voice-agent safety auditing at 100,000 calls/day. This repository contains a tested text-only prototype for completed calls and incremental turns; it is not production-ready.

## One-command build and run

With Python 3.11 or newer installed, run this single command from the repository root:

```powershell
python run.py
```

`run.py` compiles the `src/` package and runs the checked-in two-turn sample. It uses the exported model with Python’s standard library, so the sample does not need Docker or a package install. Measured local time: **1.005 seconds**. Output includes call/turn evidence; `no_flags_detected` is not a guarantee of safety.

An optional pinned container is also defined: `docker build -t voiceguard:local . && docker run --rm voiceguard:local`. Docker Desktop’s system service is stopped/manual and this Windows account is not an administrator, so this optional route was not verified.

## Tests and development

```powershell
python -m venv .venv
.venv/Scripts/Activate.ps1
python -m pip install -r requirements-dev.txt
$env:PYTHONPATH="src"
python -m unittest discover -s tests -v
python scripts/verify_release.py
```

To reproduce training and the duplicate-aware grouped holdout, run `python scripts/train_text_baseline.py --csv notebooks/data/voiceguard/nemotron/metadata.csv`. The training/evaluation dependencies are pinned. To confirm the exported standard-library model matches the trained reference pipeline, run `python scripts/verify_runtime_parity.py` with the local metadata and development dependencies available.

## Flow

```text
completed call -> validation -> per-turn text baseline -> source-linked result
incremental turn -> per-call sequence buffer -> progress/finding -> final audit
```

## Evidence and limits

A duplicate-aware grouped holdout on 2,741 Nemotron prompt/response texts scored 69.7% accuracy and 69.7% unsafe recall. A 10,000-call, two-turn, single-process synthetic benchmark measured 6,018.55 calls/second (p95 0.319 ms, maximum 14.019 ms). These figures do not validate real calls, audio/ASR, bursts, concurrency, or production policy compliance. ICFD fraud labels remain separate.

## Repository map

`src/voiceguard/` contains validation, post-call, streaming, and dependency-free inference modules; `scripts/` contains training, parity, benchmark, and release checks; `models/` contains the exported runtime model; the training-only artifact stays local; `tests/` contains automated checks; `docs/` contains contracts, phase reports, decisions, and benchmark evidence; `notebooks/` contains dataset EDA. `SUBMISSION.md` is a draft pending candidate details and the final frozen commit SHA.
