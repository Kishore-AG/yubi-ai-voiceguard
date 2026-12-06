# DRAFT — technical content filled; candidate/release fields remain open

**Submission Header: Problem 4 — AI Voice Agent Safety & Invariant Verification**  
**Candidate Name:** [Full Name]  
**Institution & Roll Identifier:** [College | Roll Number]  
**GitHub Repository Link:** https://github.com/Kishore-AG/yubi-ai-voiceguard  
**Target Commit Hash:** [Freeze SHA before confirmed cutoff]

## 1. Problem Definition

Build a framework to continuously audit voice agents for policy violations and safety breaches, with an assignment target of 100,000 calls per day. This repository is a text-only prototype; it does not yet meet production or real-call validation requirements.

## 2. Solution Approach with usecase

A completed call is validated, each turn is scored, and any unsafe prediction is returned with call, turn, sequence, text, and available time. Incremental turns are buffered by call and sequence; progress can be emitted before completion. Incomplete calls remain incomplete. TF-IDF plus logistic regression was selected as a small reproducible baseline after EDA; its simplicity trades away audio, context, and robust policy coverage.

## 3. User Interface Design wherever applicable

No graphical UI is applicable to this evaluation prototype. The interface is a JSON CLI and Python call/turn API.

## 4. System Architecture & Technical Approach

A text vectorizer maps word unigrams/bigrams to sparse features; balanced logistic regression predicts safe/unsafe. Training uses pinned packages; a verified JSON export enables standard-library inference. Post-call and streaming paths share validation and per-turn scoring. The grouped holdout keeps prompt/response items from one source row together. ICFD fraud labels are not mapped to safety labels.

## 5. Invariants, Concurrency & Edge Conditions

Tests cover incomplete calls never receiving a clear result, unique contiguous turn IDs/sequences, nondecreasing timestamps, evidence tied to the correct call/turn, duplicate idempotence, conflicting duplicate rejection, gap buffering, and isolation of concurrent in-process calls. See `tests/test_postcall.py` and `tests/test_streaming.py`. The stream state is in-memory only.

## 6. Empirical Benchmarks & Performance Metrics

On one grouped random holdout (2,196 train / 545 test, Python 3.11.9, scikit-learn 1.6.1), accuracy was 69.7%; unsafe precision 70.4%, recall 69.7%, F1 70.1%. On Windows 10 (Python 3.11.9, 8 logical CPUs), serial two-turn synthetic text, 10,000 calls took 1.6615 s: 6,018.55 calls/s, p50 0.085 ms, p95 0.319 ms, max 14.019 ms. The one-command compile/run sample took 0.335 s. No audio, burst, hardware, or real-call assumptions are validated.

## 7. Trade-Off Analysis & Scalability Limits

Per-turn text vectorization/inference is the measured serial hot path. The 10× average daily rate test passed in this narrow workload; concurrency, queue growth, CPU/memory, and real audio remain unmeasured. Batching turn inference and profiling bounded workers are proposed next; no 10× production capacity claim is made.

## 8. AI Assistance Audit Log (Mandatory)

OpenAI Codex (GPT-6) assisted with research, coding, and tests. A streaming bug marked a received but buffered turn as missing; an invariant test identified it, gap reporting was fixed, and the final 41-test suite passed. Earlier notebook issues and fixes are recorded in `docs/AI_ASSISTANCE_LOG.md`.
