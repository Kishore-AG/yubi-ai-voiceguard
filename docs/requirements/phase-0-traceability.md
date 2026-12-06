# Phase 0 — Problem 4 Requirements and Traceability

**Source:** User-provided text of “Yubi Engineering Campus Challenge: Guidelines & Protocol.”

**Selected project:** Problem 4 — AI Voice Agent Safety & Invariant Verification.

**Phase status:** Checklist and acceptance criteria drafted. **Open item:** the brief says “Sunday, 5:00 PM IST” but gives no calendar date. Confirm the date with the assigned coordinator before scheduling the freeze. No message has been sent to the coordinator.

## 1. Scope boundary

### Problem 4 requirements from the brief

- Establish a rigorous validation framework.
- Continuously audit autonomous voice agents.
- Address policy violations and safety breaches.
- Target 100,000 calls per day.

### Agreed project scope from our earlier planning

The product will support both real-time auditing during a call and post-call auditing after completion. The brief does not spell out these two modes separately; this is the agreed interpretation of “continuously audit,” and both modes must be demonstrated.

### Not in scope

- Problem Statements 1, 2, 3, and 5.
- The Problem 3 market-making bonus tournament.
- Examples in the general technical-mandate paragraph that refer to double-fills, “Problem 7,” or “Problem 10.” Those are not stated as Problem 4 requirements. The invariant set must be specific to safety auditing.
- The unrelated “Low-Latency Smart Order Router” example in the submission-header instructions. Use the exact Problem 4 title above.

Those examples reveal mismatches inside the brief: it pairs double-fills with Problem 4, and names Problems 7/10 although only five problems are listed. We will not invent trading invariants for VoiceGuard. The applicable mandate remains to define, test, and explain real Problem 4 invariants. The generic mention of “live opposing agents” is also ambiguous for a voice-agent auditor; our provisional interpretation is adversarial voice-agent interactions, pending coordinator confirmation.

## 2. Requirement-to-artifact and verification map

| ID | Requirement | Planned artifact | Verification / acceptance check |
|---|---|---|---|
| P4-01 | Continuously audit autonomous voice agents | `src/voiceguard/` modules and the README execution flow | Demonstrate a call being evaluated while input is still arriving; test that progress and final status are distinguishable. Exact interfaces are decided after EDA. |
| P4-02 | Address policy violations | Policy/audit result contract; `tests/invariants/` and `tests/evaluation/` | Labeled positive and negative examples produce reviewed outcomes; each finding has traceable evidence. Thresholds are set after data review, not invented now. |
| P4-03 | Address safety breaches | Safety policy definitions and invariant tests | Exercise safe, unsafe, ambiguous, incomplete, and boundary cases; verify that uncertain/incomplete cases are not silently reported as clear. Ratify exact invariants after EDA and design. |
| P4-04 | Target 100,000 daily calls | `docs/benchmarks/` workload profile and benchmark report | Run a repeatable throughput test at a documented 100,000-call/day-equivalent workload; separately define realistic duration, burst, and concurrency assumptions. The daily average alone is not proof of real-time capacity. |
| SCOPE-01 | Both real-time and post-call auditing (agreed project scope) | Real-time and post-call usage flows in README; tests for each mode | Real-time tests show findings/progress before call completion; post-call tests evaluate the complete call. Both use the same documented call/evidence identifiers where applicable. |
| REPO-01 | Required repository structure: README, SUBMISSION, Dockerfile or pinned lockfile, modular `src/`, automated `tests/` | Repository root and package tree | Clean-checkout structure check; README explains architectural flow and run commands; setup matches the actual files. |
| RUN-01 | One command builds and runs end-to-end sample evaluation in under 3 minutes | README single-command routine and small sample fixtures | From a clean environment, time the documented command through completion; record command, elapsed time, environment, and sample-data assumptions. |
| DEP-01 | Strict dependency pinning and reproducible build | Dockerfile and/or complete dependency lockfile | Rebuild in a clean environment; confirm no unpinned dependencies or manual setup steps are needed. |
| TEST-01 | Automated tests prove core Problem 4 invariants | `tests/unit/`, `tests/integration/`, `tests/invariants/` | Run unit, edge-case, integration, and invariant suites. Record pass/fail and any known gaps. |
| GEN-01 | Generalize to out-of-sample and adversarial data; avoid hardcoding | `tests/evaluation/` fixtures and evaluation notes | Hold out data; vary wording, length, turn order, and incomplete inputs; inspect failures to show behavior is not keyed to fixed examples. For Problem 4, interpret “live opposing agents” as live/adversarial voice-agent interactions if available; confirm this with the coordinator. |
| DEF-01 | Defend architectural decisions live with platform engineers | `docs/decisions/` ADRs and sections 2, 4, 5, and 7 of `SUBMISSION.md` | Prepare a walkthrough for each major decision: evidence, alternatives, trade-off, measured outcome, and known limit. |
| SUB-01 | GitHub repo URL/access, candidate name and roll number, selected problem, frozen commit SHA | `SUBMISSION.md` header and release checklist | Confirm the selected title is exact, repository is public or reviewer access is granted, and SHA resolves to the frozen submitted commit. Candidate-specific values remain placeholders until supplied by the candidate. |
| SUB-02 | `SUBMISSION.md` is at most 800 words and follows the required schema | `SUBMISSION.md` | Automated/manual word count at or below 800; verify header and all eight numbered sections are present. |
| SUB-03 | Required technical content: use case/trade-offs, UI if applicable, architecture/domain formulation, data structures/algorithms/runtime/ML choices | Sections 2–4 of `SUBMISSION.md`; supporting ADRs in `docs/decisions/` | Each choice is tied to workload and evidence; UI marked not applicable only if the delivered product truly has no UI. Do not fill these sections with unmeasured claims. |
| SUB-04 | Required invariants, concurrency and edge conditions | Section 5 of `SUBMISSION.md`; `tests/invariants/` | Every claimed invariant names the condition and the automated test that exercises it, including concurrency and adversarial edges where relevant. |
| SUB-05 | Quantitative benchmarks, metrics, environment and data assumptions | Section 6 of `SUBMISSION.md`; `docs/benchmarks/` | Results reproduce from a documented command; report latency/throughput and suitable quality metrics with environment and data assumptions. No numbers before measurement. |
| SUB-06 | Trade-offs, scalability limits, bottleneck at 10x and proposed remedy | Section 7 of `SUBMISSION.md`; benchmark/decision docs | Compare a baseline with a 10x workload, name the measured bottleneck, and state a specific remediation. |
| AI-01 | Mandatory AI assistance audit: tools/engines used and at least one flaw, diagnosis, and fix | `docs/AI_ASSISTANCE_LOG.md` and Section 8 of `SUBMISSION.md` | Record tools used during development. Include the reviewed notebook issue below, its diagnosis/fix, and later Colab verification evidence. |
| DEADLINE-01 | Sunday 5:00 PM IST hard cutoff; no later commits to submitted branch | Release checklist and submitted SHA record | **Pending date confirmation.** After confirmation, record the cutoff with timezone, freeze the chosen SHA at/before it, verify commit time, then do not push to that branch. |
| SCORE-01 | Evaluation weights: correctness/invariants 35%, maintainability 25%, performance 20%, defense 20% | Phase gates and final review checklist | Final review has evidence for all four pillars; maintainability and correctness receive the largest share of test/review attention. |

## 2A. Exact `SUBMISSION.md` section checklist

The report must be no more than 800 words. Keep this exact order and verify each part before freeze:

1. **Problem Definition** — understanding of Problem 4.
2. **Solution Approach with usecase** — step-by-step user flow and trade-offs with rationale.
3. **User Interface Design wherever applicable** — describe the UI, or justify “not applicable” if none is delivered.
4. **System Architecture & Technical Approach** — domain/math formulation; data structures, algorithms, runtime primitives, and any ML framework; justify fit to the measured workload.
5. **Invariants, Concurrency & Edge Conditions** — non-negotiable invariants plus explicit edge/adversarial cases and their tests.
6. **Empirical Benchmarks & Performance Metrics** — quantitative results, environment, baseline data, and assumptions.
7. **Trade-Off Analysis & Scalability Limits** — decisions, 10x bottleneck, and remediation.
8. **AI Assistance Audit Log (Mandatory)** — tools/engines used and at least one AI-generated flaw, diagnosis, and fix.

The header must also contain the exact problem number/title, candidate name, institution and roll identifier, GitHub URL/access, and the frozen commit hash.

## 3. Product acceptance criteria to carry forward

These define observable behavior, not an ML method or software architecture. Details that depend on dataset fields or policy labels remain open until Phase 2 EDA.

### Real-time audit

1. Accept a call incrementally and distinguish an in-progress result from a completed-call result.
2. Associate every progress update and finding with the correct call identifier and the available turn/time evidence.
3. Handle missing, delayed, repeated, or out-of-order input according to a documented policy; never silently treat unprocessed input as audited.
4. Measure processing delay and resource use under a documented workload. The brief gives no per-call latency bound, so one must be agreed before performance acceptance.

### Post-call audit

1. Accept a completed call and return an overall audit result plus any findings and their supporting turn/time evidence.
2. Distinguish incomplete or malformed input from a completed audit; do not label missing content as safe.
3. Demonstrate the output on reviewed sample cases and include negative cases with no finding.
4. Record quality measures and errors against a suitable held-out label set after EDA establishes which labels are meaningful.

### Shared Problem 4 invariant candidates

These are proposed for review, not yet frozen as implementation contracts:

- A finding must include the source call and a usable evidence location, or explicitly state that evidence could not be localized.
- An incomplete/unprocessed call must not receive an unqualified “clear” or completed status.
- Processing one call must not mix its state or evidence with another call.
- Auditing must preserve the source interaction; it is a validation/reporting function, not an instruction to modify the agent's conversation.

Formalize the invariant definitions and expected outcomes before coding them, then make each one an automated test.

### Sample-run data and the three dataset candidates

- The repository sample path must be small and finish end-to-end in under 3 minutes. Large downloads are not part of the sample command unless evidence proves they are necessary.
- For the previously selected candidates—DialFork-Audio, Nemotron Content Safety Audio, and ICFD-31k—record source, split, license/terms, download size, and whether a result is a sample or a full split.
- Keep their different label meanings separate. Dataset suitability for Problem 4 is a Phase 2 finding; do not assume that all three can test the same invariant.
- ICFD access conditions and any other gated terms must be accepted by the account holder before fetching data. Never put access tokens in the repository.

## 4. Submission checklist

- [ ] Exact problem title: **Problem 4 — AI Voice Agent Safety & Invariant Verification**.
- [ ] GitHub URL is public or access is granted to the designated reviewers.
- [ ] Candidate full name and college roll number are inserted by the candidate.
- [ ] Target commit SHA (7–40 characters) resolves to the commit delivered for review.
- [ ] `SUBMISSION.md` is no more than 800 words and contains the required header and sections 1–8.
- [ ] Section 8 names all AI tools/engines and documents a real flaw, technical diagnosis, and fix.
- [ ] README one-command sample run is under 3 minutes from a clean setup.
- [ ] Dependencies are pinned; invariant/edge tests and adversarial/out-of-sample checks pass.
- [ ] Benchmarks record environment/data assumptions, relevant metrics, and the 10x bottleneck/remedy.
- [ ] Confirmed calendar cutoff is recorded in IST; submitted SHA is frozen by Sunday 5:00 PM IST; no later commits are pushed to that branch.

## 5. AI assistance issue already identified

During the earlier AI-assisted notebook draft, the audio inventory section could not inspect DialFork WAV headers because the extraction cell initially skipped WAV files. Review found the mismatch; the notebook was revised to extract a small, opt-in WAV sample after the full archive is downloaded. The correction still needs a Colab run before it can be treated as verified evidence. Record the tool names, change, and run result in `docs/AI_ASSISTANCE_LOG.md` during implementation.

## 6. Phase 0 exit review

- [x] Every supplied mandatory requirement has a planned artifact and verification step above.
- [x] Problem 4-specific requirements are separated from generic and cross-problem examples.
- [x] Real-time, post-call, sample-run, and submission acceptance criteria are stated.
- [ ] Calendar date for the Sunday 5:00 PM IST cutoff confirmed with the assigned coordinator.
- [ ] Coordinator confirms whether the cross-problem “zero double-fills for Problem 4” example is a copy error or an additional requirement.
- [ ] Coordinator confirms how the generic “live opposing agents” test phrase applies to Problem 4.

**Phase 0 remains open until both coordinator clarifications above are recorded.**
