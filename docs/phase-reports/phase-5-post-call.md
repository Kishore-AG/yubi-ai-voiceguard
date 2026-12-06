# Phase 5 — Post-call prototype

**Status:** Prototype path and tests pass; real-world validation remains open.

Completed calls require unique IDs and contiguous turns. Incomplete calls return `incomplete` and `audit_performed: false`. Each turn is scored by the Nemotron text baseline. Findings include call/turn/sequence/speaker/text, optional timestamp, score, and field path. A result with no findings is not a safety guarantee.

Grouped holdout: 2,196 train / 545 test examples from 1,928 source rows. Accuracy 0.6972; unsafe precision 0.7044, recall 0.6968, F1 0.7005 (support 277). Confusion matrix, safe/unsafe order: `[[187,81],[84,193]]`. The sample CLI produced a two-turn JSON result. Final full suite: 41 passed in 3.084 seconds.

Limits: synthetic labels, one random grouped holdout, no audio/ASR or real-call validation.
