# Phase 4 — End-to-end sample path

**Status:** The required one-command local build/run passes.

Run `python run.py` from the repository root. It compiles `src/`, loads the standard-library runtime model, audits the checked-in two-turn sample, and prints evidence-linked JSON. Measured time on Python 3.11.9 / Windows 10: **1.005 seconds**, within the three-minute requirement. Runtime inference needs no package installation. The complete project suite passed 41 tests in 3.084 seconds. The exported runtime model matched the sklearn reference pipeline across all 2,741 labeled Nemotron texts; maximum probability error was 8.88e-16.

Optional Docker build remains unverified. Docker Desktop's system service is stopped/manual, and the current Windows account is not an administrator, so it could not start.

The output is a synthetic text-only baseline result, not audio or production safety validation.
