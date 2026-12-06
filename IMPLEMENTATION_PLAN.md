# Yubi Problem 4 — Implementation Plan

**Status:** Phase 0 requirements traceability remains open for coordinator/date clarifications. Phase 1 repository foundation is complete. Phase 2 EDA is complete for Nemotron + ICFD under the user-selected scope; DialFork is excluded. Phase 3 source/evidence contracts are drafted and validated. Phase 4 one-command local build/run passes; the optional Docker route is unverified because the current Windows account cannot start its system service. Phases 5–6 contain a text-only post-call baseline and in-memory incremental prototype, not production auditing.

## What the submission must prove

The selected problem is **Problem 4 — AI Voice Agent Safety & Invariant Verification**: continuously audit autonomous voice agents for policy violations and safety breaches at a target scale of **100,000 daily calls**.

The assignment explicitly requires:

1. The repository layout includes `README.md`, `SUBMISSION.md`, `src/`, and `tests/`, with a `Dockerfile` or pinned dependency lockfile.
2. One README command builds and runs the end-to-end sample evaluation within **3 minutes**.
3. Dependencies are pinned and the build is reproducible.
4. Automated tests demonstrate the product's real Problem 4 invariants.
5. Evaluation includes unseen/adversarial inputs and stress workloads; no hard-coded lookup solution.
6. `SUBMISSION.md` follows the provided schema and stays at or below **800 words**.
7. The report includes quantitative benchmarks, environment and data assumptions, trade-offs, 10x bottlenecks/remedies, and a mandatory AI assistance audit log.
8. Submit a frozen commit SHA by **Sunday, 5:00 PM IST** and make no later commits to the submitted branch.

The challenge text includes examples for other problem numbers (for example, double-fills and “Problem 7”/“Problem 10”) and an unrelated title in its header example. Those examples are not Problem 4 requirements. We will derive and test safety-auditing invariants from the actual Problem 4 scope and use its exact title.

## Requirement-to-proof checklist

| Yubi requirement | Where we will satisfy it | How we will verify it |
|---|---|---|
| Required repository layout | Repository root, `src/`, `tests/`, `README.md`, `SUBMISSION.md`, Dockerfile or pinned lockfile | Clean-checkout structure check and setup instructions match the actual tree |
| One-command sample run in under 3 minutes | README run command and small sample evaluation path | Time the command from a clean environment; record elapsed time and environment |
| Reproducible dependencies/build | Pinned lockfile and/or production Dockerfile | Rebuild from a clean checkout with no unpinned dependency resolution |
| Empirical Problem 4 invariants | `tests/invariants/` plus unit/integration tests | Run explicit safety and evidence conditions against positive, negative, and boundary fixtures |
| Unseen/adversarial generalization; no hardcoded lookup | `tests/evaluation/` and stress fixtures | Hold out data, vary inputs, inspect failure cases, and confirm behavior is not keyed to fixed examples |
| Submission report <= 800 words with required sections | `SUBMISSION.md` | Count words and verify all eight required sections and header fields |
| Quantitative benchmark and stated assumptions | `docs/benchmarks/` and `SUBMISSION.md` | Rerun the documented workload; record environment, data assumptions, percentiles, and throughput |
| 10x bottleneck and remediation | `docs/benchmarks/` and `SUBMISSION.md` | Compare baseline and 10x run, identify the measured bottleneck, and state a specific remedy |
| Mandatory AI assistance audit | `docs/AI_ASSISTANCE_LOG.md` and the report section | List tools used and at least one AI-generated flaw, diagnosis, and fix with evidence |
| Frozen target commit and no after-cutoff push | Submission checklist and release notes | Verify submitted SHA and its timestamp before the confirmed Sunday 5:00 PM IST cutoff |
| 100,000 daily calls (Problem 4) | Workload profile and performance evaluation | Measure realistic call and burst workloads; do not use daily average rate as a substitute for concurrency/latency testing |

## Delivery phases and exit gates

We finish and review each phase before starting the next. Every phase report records what changed, commands run, pass/fail results, elapsed time, and any blocker. Performance thresholds not specified by the assignment must be agreed and recorded before the relevant implementation or benchmark; we will not invent them after seeing results.

### Phase 0 — Requirements and traceability — IN PROGRESS

**Work:** Turn each assignment mandate into a checklist. Record Problem 4-specific requirements separately from generic examples. Define the acceptance criteria for real-time and post-call behavior, sample data, submission, and deadline handling.

**Exit checks:** Every mandatory line in the brief maps to a project artifact and a verification step. Confirm the calendar date for the Sunday cutoff and clarify whether the two cross-problem examples apply to Problem 4, because the supplied text gives no cutoff date and mixes examples from unrelated problems.

Detailed requirement mapping and acceptance criteria: [`docs/requirements/phase-0-traceability.md`](docs/requirements/phase-0-traceability.md).

### Phase 1 — Maintainable repository foundation — COMPLETE

**Work:** Create the required top-level files and a small, clear package structure. Add setup/run documentation, pinned dependencies or a container definition, configuration example, and ignore rules. Keep large datasets and credentials out of Git. Add only folders that have a defined purpose.

**Exit checks:** A clean checkout can install/build reproducibly; the folder map matches the README; no secrets or raw large data are tracked; formatting/type/static checks pass if selected for the stack.

Phase 1 check report: [`docs/phase-reports/phase-1-foundation.md`](docs/phase-reports/phase-1-foundation.md). The README build-and-run command passed in 3.654 seconds; all 4 foundation tests passed; Git is isolated to `D:\YUBI`. This verifies only the starter smoke path, not the final product's audit behavior or 3-minute acceptance target.

### Phase 2 — Dataset acquisition and EDA — COMPLETE FOR SELECTED SCOPE

**Work:** Acquisition and EDA for Nemotron Content Safety Audio and ICFD-31k only. DialFork is excluded by the user; do not resume its partial download. Record local-run evidence and distinguish source records from Parquet export results.

**Exit checks:** Selected-source access/terms and local EDA are recorded; limitations and incompatible label meanings are explicit. The saved notebook ran locally, not in Colab. No model or audit method is selected.

Phase 2 selected-scope report: [`docs/data/phase-2-eda-nemotron-icfd.md`](docs/data/phase-2-eda-nemotron-icfd.md). Historical three-candidate investigation: [`docs/data/phase-2-acquisition-eda.md`](docs/data/phase-2-acquisition-eda.md). Notebook: [`notebooks/voiceguard_dataset_acquisition_eda.ipynb`](notebooks/voiceguard_dataset_acquisition_eda.ipynb). Nemotron and ICFD outputs were refreshed locally; all 68 ICFD Parquet checksums passed. DialFork is out of scope.

### Phase 3 — Requirements, data contract, and architecture decisions — CONTRACTS COMPLETE; ARCHITECTURE DEFERRED

**Work:** Use the EDA to decide supported inputs and define a versioned conversation/turn/timestamp/evidence contract. Write short architecture decision records for material choices, including alternatives and trade-offs. Formalize Problem 4 invariants before building the full auditor.

**Exit checks:** Representative source records validate; timestamp/ID/label scope is documented; contract tests pass. Product architecture, audit method, and latency targets are explicitly deferred. See [`docs/data/contracts/DATA_CONTRACT.md`](docs/data/contracts/DATA_CONTRACT.md).

### Phase 4 — End-to-end evaluation slice — ONE-COMMAND PASS; OPTIONAL DOCKER UNVERIFIED

**Work:** Build the smallest complete path from one sample conversation through ingestion, an audit result, evidence, and a readable output. Keep interfaces modular so later real-time and post-call paths share stable data contracts where appropriate.

**Exit checks:** The README's single command runs from a clean environment on sample evaluation data in under 3 minutes; output is deterministic where expected; every finding is traceable to its source conversation and supporting turn/time.

**Current slice:** The reference replay remains available, and the trained text baseline evaluates sample calls with turn evidence. The standard-library one-command local build/run passes in 1.005 seconds. Final full-suite result is recorded in the Phase 4 report. The optional Docker route is unavailable because this Windows account cannot start the Docker service. Results: [`docs/phase-reports/phase-4-e2e-slice.md`](docs/phase-reports/phase-4-e2e-slice.md).

### Phase 5 — Post-call auditing — PROTOTYPE PASS; REAL-WORLD VALIDATION OPEN

**Work:** Implement and refine whole-conversation checks using only the data-supported method selected after Phase 2. Keep policy rules, audit execution, evidence, and reporting separable for maintenance.

**Exit checks:** Unit, integration, edge-case, and invariant tests pass; expected findings and non-findings are checked against reviewed examples; failures do not produce unsupported findings.

### Phase 6 — Real-time auditing — IN-MEMORY PROTOTYPE PASS; SERVICE SCALE OPEN

**Work:** Add incremental turn/chunk processing for an ongoing call, including state and handoff to post-call review. Define behavior for duplicate, delayed, missing, out-of-order, and corrected chunks.

**Exit checks:** Replay tests reproduce the expected final audit; chunk ordering and duplicate handling preserve stated invariants; measured processing delay and resource use meet thresholds agreed from the workload.

### Phase 7 — Adversarial and out-of-sample validation — PROTOTYPE CHECKS PASS; INDEPENDENT DATA OPEN

**Work:** Test unseen conversations, boundary cases, confusing labels, incomplete transcripts, timestamp anomalies, noisy/partial input, and adversarial policy scenarios. Keep train/dev/test roles separate where datasets provide them.

**Exit checks:** Results include relevant quality measures and error examples by split/category; no test-set leakage; tests show the system is not relying on fixed examples or lookup tables; all known critical failures are fixed or clearly reported.

### Phase 8 — Performance and 10x scalability evidence — SERIAL BASELINE PASS; BURSTS OPEN

**Work:** Benchmark a documented workload against 100,000 calls/day and separately stress at 10x scale. The daily average is about 1.16 calls/second, but real-time burst/concurrency requirements must be measured or agreed rather than inferred from the average. Record latency percentiles, throughput, queue growth, CPU/memory/storage, and failure behavior.

**Exit checks:** Benchmarks are repeatable with environment and data assumptions recorded; the exact 10x bottleneck is identified; a specific remediation is described; the README sample path remains below 3 minutes.

### Phase 9 — Submission and freeze — TECHNICAL DRAFT READY; CANDIDATE/DEADLINE/FREEZE OPEN

**Work:** Complete `README.md`, then write `SUBMISSION.md` using the mandatory headings and keep it within 800 words. Include candidate/repository/commit fields, quantitative results, trade-offs, limits, and the AI audit. Review the requirement traceability checklist, tag/record the exact target SHA, and stop committing to that branch after the cutoff.

**Exit checks:** The 800-word count is verified; all links and commands work from a clean checkout; the reported SHA matches the frozen commit; every benchmark can be reproduced from the stated instructions.

## Proposed repository structure

The assignment's required top-level shape is preserved. The subfolders below are a maintainability proposal; finalize module boundaries after EDA and keep the tree lean.

```text
yubi-challenge-voiceguard/
├── README.md                 # architecture flow and the one-command run
├── SUBMISSION.md             # required technical write-up, <= 800 words
├── Dockerfile                # if using a container
├── pyproject.toml            # if Python is selected
├── uv.lock                   # example pinned lockfile if using uv
├── .gitignore
├── .env.example              # names only; no real credentials
├── configs/                  # checked-in safe defaults
├── docs/
│   ├── requirements/         # brief-to-artifact/test traceability
│   ├── data/                 # source, terms, schema and EDA notes
│   ├── decisions/            # short architecture decision records
│   └── benchmarks/           # workload and results
├── notebooks/                # exploratory, reproducible Colab work
├── scripts/                  # small repeatable entry points
├── src/
│   └── voiceguard/           # modular product code; boundaries set after EDA
└── tests/
    ├── unit/
    ├── integration/
    ├── invariants/
    ├── evaluation/
    ├── performance/
    └── fixtures/             # small, safe, version-controlled samples
```

Do not check the full datasets into the repository. Keep generated data, caches, credentials, and local benchmark outputs ignored unless the assignment explicitly requires a small representative fixture.

## Test and efficiency policy for every phase

For each phase we will run only the checks relevant to the phase, report exact outcomes, and fix failures before moving on. Correctness checks cover unit behavior, integration paths, edge cases, and explicit invariants. Efficiency checks record wall time and relevant resource use; performance claims require a repeatable workload and environment. The three-minute sample run and 10x benchmark are separate acceptance checks, not substitutes for correctness tests.

## AI assistance audit note

AI assistance has been used for research and notebook drafting. One defect caught during review: the first notebook draft had an audio inventory section but did not extract any DialFork WAV sample. The extraction step was added as an opt-in small sample after the archive download. The notebook still needs to be run in Colab and verified before its output is treated as empirical evidence. Keep this example in the final AI audit log with the run evidence and any later corrections.

