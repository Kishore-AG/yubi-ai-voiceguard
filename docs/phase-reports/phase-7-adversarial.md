# Phase 7 — Holdout and adversarial checks

**Status:** Prototype checks pass; independent out-of-sample validation remains open.

The grouped split keeps prompt/response examples from each source row together and joins rows sharing normalized duplicate utterances; train/test group overlap is zero. The final automated project suite passed 41 tests in 3.084 seconds. On 545 held-out synthetic examples, accuracy was 69.7% and unsafe recall 69.7%. Contract/invariant tests cover incomplete calls, sequence gaps, repeated/conflicting turns, timestamp ordering, blank text, invalid IDs, and concurrent separate calls.

This is one randomized split from one synthetic corpus. It does not satisfy independent-corpus or real-agent adversarial evaluation; there is no released real-call data.
