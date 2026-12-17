# RHEA-QCI v0.61 — Native Recursive Referential Hypothesis Reconciliation and Level 0 Controller

**Research status:** Experimental continuation; not a general-release system.  
**Date:** 2026-12-12 (America/Detroit).  
**Provenance:** Zadien Labs RHEA-QCI, continued from the v0.56 selected baseline and frozen v0.57–v0.60 experimental deltas.  
**Source modifications:** No upstream repository or inherited baseline files modified.  
**Inference:** Native RHEA methodology only; no pretrained transformer, external LLM, embeddings, or third-party semantic parser.

## 1. Scientific question

Can RHEA-QCI acquire a measurable, auditable capability to bind a reference across sentences, use source-explicit semantic equivalences, and choose a safe output action—without sacrificing native PMR authority, evidence provenance, or established regression behavior?

The level-0 aim is a small **observe → form hypotheses → reconcile → authorize → act → remember** loop, not a claimed artificial brain, AGI, or unrestricted language model. Existing v0.60 bounded semantic constructors had improved controlled decisions but showed no improvement on an earlier reserved natural-prose holdout.

## 2. Recovered provenance

The actual hierarchy was reconstructed from the original v0.56 parent research ZIP, its embedded v0.55/v0.54 ancestry, and the v0.57–v0.60 delta archives. Parent v0.60 answers were re-executed and compared *exactly* with the authenticated archived v0.60 decision records. Any parent mismatch would abort evaluation. Source and controller code SHA-256 were recorded in each v0.61 decision receipt.

Selected invariant: an admitted v0.61 answer must have (a) a source text date substring, (b) exact source index, (c) valid owner/scope, (d) nonconflicting candidate semantics, (e) an unchanged native RHEA-PMR gate output, and (f) matching local/parent PMR authority roots. The new adapter does not modify an answer already emitted by v0.60.

## 3. Design: bounded semantic formation

### 3.1 Adjacent neuter referent hypotheses

For evidence such as:

> The bridge was inspected. It was restored in 1946.

and question *When was the bridge restored?*, the compiler admits a **candidate** whose patient `bridge` is anchored to the preceding overt noun phrase and whose date `1946` is anchored to the second sentence. The inference is permitted only for a tightly constrained complete grammatical form, an adjacent and unique antecedent, a matching passive question plan, a single date, and the source's ordinary factual-claim owner. If the preceding sentence contains competing overt subjects (*the bridge and the gallery*), the compiler records ambiguity and does not produce a proof. Reported/quoted/conditional/negative statements and deictic date corrections are blocked.

This is not free-form pronoun comprehension. The singular noun-phrase gate is syntactic and does not replace a general semantic type system.

### 3.2 Source-licensed predicate identities

For:

> In this report, refurbish means restore. The bridge was refurbished in 1946.

RHEA creates a **local, attributed** equivalence between the two predicate terms and checks whether it supports the question *When was the bridge restored?*. The equivalence is not treated as a universal synonym, an embedding similarity, or an output instruction. The event statement must independently assert an occurrence with the exact patient and date. Multiple incompatible definitions for the same source term make the identity contested; candidate output is withheld.

### 3.3 Reconciliation and immutable authority

Competing dates, ambiguous referents, explicit negation, corrections, uncertainty and scoped reports prevent new authority. New candidates enter the inherited `semantic_investigation.core.gate` unchanged. The returned answer and citation must equal the source-aligned proposal and carry matched PMR roots; a second typed authority classifier must conclude `PROOF_READY`.

No inherited semantic parser, PMR trust threshold, root storage, or source code was relaxed or rewritten. **Persistent, in-place PMR root revocation remains unimplemented**. The Level 0 ledger can veto previously emitted *output permission*, which is a narrower but testable guarantee.

## 4. Level 0 controller and mathematics

Controller state is a bounded sequence of source hashes, PMR-authorized outputs, competing hypotheses, uncertainty metrics, revocation records and hash-chained decisions. It implements five local software actions: `ANSWER`, `REQUEST_EVIDENCE`, `REQUEST_DISAMBIGUATION`, `ABSTAIN`, `REVOKE`. These are software results, **not external tool actions**.

The observed ambiguity surrogate is

`H_t = ln(1 + n_t)`, where `n_t = (#candidate propositions) + (#explicit alternative referents)`.

This is **not** Shannon entropy of a learned probability distribution and cannot establish meaning by itself. Baseline `b_t` is the median of the bounded preceding window, `Delta_t = H_t - b_t`, with robust deviation `MAD_t = median(|H_i - b_t|)`. Both increasing and decreasing anomalies are flagged when `|Delta_t| > max(0.5, 3 * 1.4826 * MAD_t)` after at least three prior observations. This detects trajectory changes but never authorizes an answer. The PMR authority check is discrete and independent of the entropy baseline.

Output entries are SHA-256 hash-chained. A later correction can revoke an emitted answer, and a byte-identical previously revoked source proof cannot be replayed in the same controller instance. The controller does not silently *forget* a contradiction or change a persistent PMR root; between-process durable revocation needs a separately designed encrypted authority store.

The `cli_v61.py` JSONL responder demonstrates output, rather than ingestion-only behavior. It accepts bounded `sentences` and `question` objects and writes `action`, `answer`, `citation`, `reason`, `authority` and audited state digest. It runs from the restored research hierarchy.

## 5. Executed benchmarks

| Evaluation | v0.60 decisions correct | v0.61 decisions correct | Newly wrong outputs | Character |
|:--|--:|--:|--:|:--|
| v0.61 development | 120/138 | **138/138** | **0** | Source-authored controlled contrasts; used for development |
| Full inherited regression | 3,539/4,518 | **3,539/4,518** | **0** | Exact parent/candidate replay, seven batches |
| Previously exposed mixed SQuAD set | 13/37 | **13/37** | **0** | Not independent; includes 25 positives + 12 actor-swap negatives |
| Previously exposed natural set | 12/25 | **12/25** | **0** | Not independent; includes 14 positives + 11 negatives |

**Controlled ablation, same 138 cases:** parent v0.60 120; coreference-only 126; explicit-definition-only 132; combined v0.61 **138**. These are development figures and cannot be interpreted as unseen generalization.

**Regression decomposition:** The inherited audit contains 2,232 answerable and 2,286 unsupported records. The previously reported 1,253/2,232 correct cited answers and 2,286/2,286 correctly rejected unsupported records are unchanged. Two incorrect positive answers remain inherited in the answerable category. The v0.61 extension did not fix those inherited errors.

**Natural-prose transfer remains unresolved:** Both previously exposed test sets produced zero new correct answers. There was no new independent-corpus human-authored benchmark in this increment. Reusing earlier SQuAD questions does not satisfy an independent generalization test.

**Controller:** Five actual RHEA-QCI session steps passed: PMR-authorized answer, correction-based revocation, revoked-proof replay blocked, competing-referent clarification request, and missing-evidence request. A hash-chain forgery was rejected. In separate synthetic state-sequence diagnostics, both upward and downward ambiguity-surrogate anomalies were detected. These tests validate a small policy automaton, not broad intelligence.

**Speed/memory:** Execution was on Linux with Python 3.13, torch CPU fallback, no CUDA device. RHEA engine bootstrap and PMR operations are included in recorded wall-clock times. Seven inherited batches reported median per-case elapsed times approximately 7–11 ms and peak process RSS approximately 1.08 GiB. Batch distributions and code hashes are in `.summary.json`. The result is not a matched GPU-to-CPU or LLM latency comparison.

## 6. Authentication and threat model

Audit results include **4,718 new decision receipts** (138 development + 4,518 regression + 37 exposed mixed + 25 exposed natural) and **five encrypted controller receipts**, for **4,723 verified receipts**. All were decrypted using the inherited `RHEACryptoMethod` and compared byte-for-byte against canonical underlying records. Independent checks rejected ciphertext tampering, wrong associated context, and wrong purpose. The private 32-byte `RHEA_v61_Receipt_Key.bin` is *not in the public ZIP*.

Authenticity proves that the recorded data have not changed under the tested key and associated data; it does **not** prove answer correctness, semantic truth, future resistance to unknown attacks, or neural intelligence. Transparent plaintext raw decisions are retained for reproducibility; private source texts and personal data should never be placed in public fixtures without permission.

## 7. Known limitations

- Bounded English syntax, date questions, and a narrow event/predicate ontology; not general sentence understanding.
- No stable representation of arbitrary anaphora, nested quotation, pragmatic reference, real-world ontological identity, or causal/world knowledge.
- No statistically learned semantic induction. The controller updates an uncertainty baseline and tracks corrections; it does not learn a new language model.
- Some safe constructions are rejected; no global proof of non-hallucination, only tested invariants.
- Competing meanings may remain ambiguous; PMR must not be weakened to force answers.
- Output revocation is local to one controller instance and not persistent PMR authority-root mutation.
- No independent human-written generalization gain and no performance comparison with current transformer baselines in this increment.
- No biological neuron simulation, quantum speedup, or quantum hardware integration was demonstrated. "QCI" is the project's interface name, not evidence of quantum computation.

## 8. Reproduce

1. Restore the original v0.56 parent ZIP and embedded ancestors with the original scripts. Restore v0.57–v0.60 deltas as sibling folders `v57/` through `v60/` of new `v61/`. Do not overwrite their sources or authenticated receipts.
2. Install the original compatible RHEA runtime, Python and `cryptography` dependencies. CPU fallback is supported. Place `RHEA_v61_Receipt_Key.bin` in the parent session directory with permissions `0600`.
3. Run `python v61/verify_v61.py` to independently verify existing receipts and source-hash consistency without rerunning inference.
4. For bounded live behavior, run `python v61/cli_v61.py --demo`; or pipe JSON Lines into `python v61/cli_v61.py`. An example line: `{"sentences":["The bridge was inspected.","It was restored in 1946."],"question":"When was the bridge restored?"}`.
5. To rerun development: `python v61/evaluate_v61.py --mode development`. To replay inherited cases, use the seven batch ranges recorded under `runs_v61/`, for example `--mode regression --start 0 --stop 500`. **Do not overwrite the archival receipts during verification.** A repeated replay is a reproducibility check, not an independent holdout.

## 9. Next architectural research target

**v0.62 — Native Semantic Structure Induction.** Instead of accumulating hand-authored surface patterns, build a typed proposition grammar induced from grounded source/response pairs, with distinct errors for missing representations, wrong role binding, negation, scope, and referential identity. Updates must be learned from admissible data, reversible or auditably versioned, and routed through PMR. Freeze truly source-disjoint, human-authored evaluation before fitting; report exact-match citation support, wrong-answer rate, abstention, action selection, update stability, speed, memory and encrypted receipts.

Any claim of replacing an LLM requires robust unseen natural-language and interactive-controller comparisons against strong transformer baselines. This v0.61 increment is a supported architectural primitive, not evidence that goal has been achieved.
