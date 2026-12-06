# ADR-001 — Text-only baseline

**Status:** Prototype choice for phases 5–7, not a production architecture approval.

Nemotron has synthetic prompt and some response safe/unsafe labels; it has no official split. ICFD's fraud labels are unrelated and excluded. We use word 1–2 gram TF-IDF with balanced logistic regression. All prompt/response items from one source row stay together; rows with normalized duplicate text are also joined into the same holdout group. The resulting train/test overlap count is zero. Each predicted finding retains call ID, turn ID, sequence, source text, and supplied time.

This baseline is inexpensive and reproducible, but lacks audio and call context. Its held-out metrics (69.7% accuracy, 69.7% unsafe recall) are insufficient for deployment. Production decisions require reviewed real-world data, quality targets and coordinator clarification.
