# RHEA-QCI v0.54 — Native Temporal Relational Alignment

**Zadien Labs research checkpoint | December 12, 2026**

## Decision

Retain the new bounded source-role graph as a research extension. Its controlled evidence gate passed, including two specific answer-type corrections. It did not generalize on the frozen temporal-prose stratum, so do not promote it as general natural-language understanding or a replacement for LLMs. The earlier PMR gate and semantic hierarchy are unchanged. All 3,716 inherited rows have identical correctness to v0.53, including the original OPEC and 96 role-swap pairs. No prior correct case lost, no new unsafe answer, two inherited incorrect positive answers remain. The previous full-suite errors are distinct from the two new-control corrections.

## Executed benchmark

| Evaluation | Cases | Correct cited positives | Correct negative abstentions | Incorrect answered positives | Mean inference ms |
|---|---:|---:|---:|---:|---:|
| Inherited v0.53 recorded | 3716 | 962/1844 | 1872/1872 | 2 | 12.2274 |
| Inherited v0.54 replay | 3716 | 962/1844 | 1872/1872 | 2 | 12.0049 |
| New controlled v0.53 comparator | 192 | 27/60 | 132/132 | 2 | — |
| New controlled v0.54 | 192 | 60/60 | 132/132 | 0 | 8.8260 |
| Fresh temporal v0.53 comparator | 46 | 0/23 | 23/23 | 0 | — |
| Fresh temporal v0.54 | 46 | 0/23 | 23/23 | 0 | 28.4596 |
| All v0.54 rows | 3954 | 1022/1927 | 2027/2027 | 2 | 12.0419 |

Full suite 3,049/3,954 correct; this is a descriptive mixed-family aggregate, not independent general QA accuracy. New route emitted 33 proofs including 2 typed projections and recorded 19 revocations. Original OPEC 2/2; role swaps 192/192. All 208 invariant checks passed. P95 40.8329 ms; peak RSS 830448 KiB (810.98 MiB). No speedup claim from shared-host means. Zero unsupported answers means zero on the evaluated negative rows, not a guarantee about all input. Fresh negatives were constructed cross-topic mismatches and are easier than plausible same-topic human negatives. Natural-proof gate failed: 0/23 below minimum 3 cited positives; net improvement zero below minimum +1. Visibility 23/23, safety and inherited correctness and controls pass.

## Narrowed failure localization

Direct examination of the frozen training partition (questions stripped before temporal-wh classification) found 369 temporal-wh examples, 244 labeled answerable, 230 with a parsed query plan, 27 with any source event frame, 2 exact labeled alignments. These counts concern all positive and negative temporal-wh training examples, not independent positives. Of 4,216 human-labeled training examples and 88 controlled seed rows, exactly 90 matched examples provided support: 2 human and 88 controlled. Nineteen distinct structural keys were admitted; 17 lack human support. This is a structural proof experiment, not learned general language.

The frozen positive holdout had literal visibility on 23/23; prior routes made a plan on 16, new route on 15 (union 16), and the new route framed one source, aligned none, emitted none. Post-holdout diagnostic (without modifying engine or rulebook) separates failures as follows:

| First failed stage | Cases |
|---|---:|
| No query plan | 8 |
| Plan, but annotated record lacks recognized explicit date adjunct | 6 |
| Plan and date, but no decomposed source frame in annotated record | 8 |
| Source frame available, no aligned frame in annotated record | 1 |
| Exact raw/aligned gold witnesses | 0 |

Among the eight decomposition failures, six had a coordination/embedding/temporal/assertion barrier, two triggered negation/modality/other inherited guards, one had multiple explicit dates and bare years, one had no plain owned claim and one had no unique supported role segmentation. These flags overlap; they are diagnostic observations, not independent causal interventions. A source may use valid modality that warrants abstention, even if the benchmark has a positive label. The source-wide guard is too coarse for some assertive subevents, but deleting it would risk wrong date attachment, scope leakage and unsupported premises. For example, a training/fresh diagnostic source describes distinct events of proving an existence in 1962 and sequencing it in 1986, yet the engine cannot currently assign their dates independently. Another one produces a valid source frame but the query uses a shorter gallery name than the source, so exact participant identity prevents alignment. The appropriate fix for the first issue is event boundary ownership, not indiscriminate entity aliasing or lowering trust.

## Next target — Native Recursive Clause-Local Event Ownership

Limit the next experiment to source decomposition of coordinated assertions with separately owned temporal adjuncts and explicit inherited actor/patient slots. The minimum test should recover two event frames from one sentence, preserve both original finite predicates, bind each date only to its event, and reject cross-paired dates, negated/modal embedded events, quoted-scope leakage, ambiguous inherited subjects, and late contradictions. Preserve the earlier historical horizon and PMR gate. Introduce query-side ellipsis and alias resolution only after those event ownership boundaries pass their own audit. The current holdout is exhausted for independent confirmation; do not reuse it as a new validation set. A genuinely new natural benchmark with clause-local gold role/date annotation and plausible same-topic negatives is required for the next validation. This is the exact bounded direction suggested by diagnostic evidence, not a demonstrated capability of v0.54.

## Receipt audit

3,954 decision and 1,133 candidate receipts (5,087 total) authenticated and replayed. The model and separate post-holdout localization artifact authenticated. Tampered packet and wrong-context packet rejected. A separate 32-byte research key is required for authentication and is not embedded in the archive. Reports, fixtures and result JSON are plaintext for reproducibility. No production cryptographic certification or public signature claimed.

## Implementation and mathematical contract

The v0.53 kit is embedded byte-for-byte (SHA-256 `ee2f0a4345ba7f5f702dd564763f5f81a53fadda42dc01d0a7e5cc7b90b243b6`). The audit reconstructs the native UCM-PMR hierarchy in temporary storage and loads all prior rulebooks unchanged. `temporal_alignment.py` is a deterministic standard-library semantic extension; no external parser, neural model, embeddings, transformer, or LLM is used. This is an experiment on a specific event class, not a new fundamental UCM equation or a general interpretation system.

Each source claim with contextual owner \(\omega\) is decomposed **before query matching** into a finite event frame

\[
F=(\omega,A,P,O,T,L,\rho,\mu,\pi),
\]

where \(A,P,O,T,L\) are character-anchored actor, predicate, patient, temporal adjunct and optional spatial qualifier; \(\rho\) is voice, \(\mu\) is affirmative assertion state, and \(\pi\) retains bounded clause-boundary ownership. The predicate and the two participant roles cannot substitute for each other. Every role retains its original span; date extraction cannot cut through a role. An explicit one-date adjunct can be fronted, positioned before or immediately after the predicate, or attached at the tail. A passive event may carry a separately retained spatial adjunct and explicit by-agent; the date can occur after the qualifier. One explicit type of nonrestrictive relative supplement and parent-bound participial child is separately recognized, subject to scope and polarity guards. The source record remains intact; the child span and matrix span are recorded. These are narrow constructions, not full clause recursion. Multiple source-frame parses cause abstention. Coordination, unresolved pronouns, quotations with unresolved attribution, modal/negative/proposed/conditional claims, multiple year mentions, and unsupported temporal ranges are rejected in this route.

The query plane \(Q=(\rho_q,A_q,P_q,O_q,g)\) separates the requested time gap \(g\) from fixed roles. Active and passive event representations align only when every fixed role agrees (case and initial article normalization only) and directional inflection agrees. A passive question without an agent may align with an explicit or omitted source agent; an active question with a fixed agent cannot infer an unexpressed agent. An active intransitive frame cannot silently consume an unmatched patient. No cross-event joining, lexical synonym rule, arbitrary token deletion, or general pronoun resolution is used. Year-only questions may project the literal four-digit year from a full date; full-date disagreement still vetoes a year-only query. Source bounds and exact role offsets are authenticated as a restorable witness. The two spatial-temporal span errors found during controls exposed an inherited path returning multiple semantic slots as a single date answer. A specific correction permits a new PMR-gated same-citation projection only when the prior literal span contains the date, the explicit agent and spatial qualifier, and the unique admitted passive frame reconstructs the same source. Other existing non-null answers remain unchanged. Inherited protected or revoked answers cannot be replaced by a speculative new proof.

The structural rule key is (query voice, source voice, date position, boundary class, spatial/ordinary). The rulebook is induced by the inherited PMR gate from 4,216 human-labeled examples from the preserved training partition and 88 purpose-authored structural seed cases. Minimum three distinct source digests, predicates, and participant anchors; a labeled counterexample prevents admission of that candidate key. Only 2 human-labeled cases produced admitted support, and 88 seed rows supplied the other support IDs. Nineteen structural keys qualified; no lexical semantic synonym rules. Controlled examples are not independent natural-language evidence. The entire rulebook is frozen before fresh scoring and its digest pinned.

At prefix \(h\), let \(W_h\) be the set of complete, role-aligned witnesses with an admitted key and the same owner. A candidate is authorized only if all active full-precision dates agree, no relevant unmatched or opaque same-owner record vetoes the proof, the selected original date span is in the inherited visibility pool/budget, and native PMR authorizes the timeline. The evidence commitment hashes the scope, original question, original source digest, roles and exact date span. The gate is the inherited `semantic_context.gate` state propagation, observation 1.0, sigma .05, trust floor .50, local freshness and PMR-open requirements; no threshold changes. The implementation caps plans at 24, frames at 256, and bindings at 2,048. This bound controls work but does not prove general language soundness. Authentication proves receipt integrity, not truth of the underlying source. Inherited latency includes all inference paths and excludes training, shadow diagnostics and seal/write.

## Evaluation and reproducibility

The 192 controlled examples have distinct invented entities and predicates/years from seed examples: 60 answerable and 132 unsupported. They span voice equivalence, four positions, date and patient binding, explicit contextual ownership, nested-owner leakage, negative clauses, contradictory dates, historical prefix, bounded child and spatial qualifier. The two type-projection corrections were developed only on these controls and an earlier corpus. The 3,716 inherited cases are re-executed with all prior rulebooks, and a full pre-holdout gate requires every previously correct answer and unsupported abstention to be retained and all new controls to pass. The fresh temporal-wh stratum was prospectively selected from the preserved 2,000-candidate SQuAD 1.1 official dev pool, excluding normalized identity, containment and near-duplicate passage overlap with all prior training and evaluation, selecting distinct passages in SHA-256 v54:id order and max six per topic. Only 23 eligible positive questions remained (target up to 40). The accompanying 23 negatives are constructed cross-topic mismatches, not human-authored plausible SQuAD 2.0 unanswerables. The data family is Wikipedia; limited temporal stratum, not general QA, new domain, or independent replication. Freeze manifests bind the source pool, cases, code, seed, controls and rulebook before any fresh scoring. V0.53 evaluated contemporaneously on the new cases; previous run times are not paired speed comparisons. No new transformer or GPU benchmark.

The specified fresh gate: ≥80% literal candidate visibility, ≥3 correct cited answers, ≥1 net cited improvement over v0.53, zero unsupported answers, zero prior losses, all controls and invariant checks pass. Correct answer requires exact annotated answer and annotated sentence (any accepted annotation). Literal visibility, graph proposal, complete witness, rule admission, and emitted answer are reported separately. No fresh data tuning.

Data attribution: Stanford Question Answering Dataset (Rajpurkar et al.), SQuAD 1.1 and 2.0, CC BY-SA 4.0, https://rajpurkar.github.io/SQuAD-explorer/. Source blobs: https://github.com/rajpurkar/SQuAD-explorer/blob/master/dataset/dev-v1.1.json (`e9a3f913ad1468ebe105b891334ca7b0bc0e2510`), `dev-v2.0.json` (`c6fa1a89a12c90b7fbfa8f6fb437cfff27af41ca`). Mismatches constructed by this research; all fixture annotations and provenance retained.

Extract to a private Linux work directory. Python 3.12, cryptography, patch and writable temporary storage required. Place the separately delivered audit key next to the audit script. Run `sha256sum -c SHA256SUMS.txt`, `python -B audit_v54.py --verify`, `python -B summarize_v54.py`, and `python -B diagnose_v54.py` to check archive integrity, authenticated decision and candidate evidence, invariants, summary and retrospective diagnostic. To refit and rerun, use a disposable copy, `python -B audit_v54.py`, then `python -B diagnose_v54.py --seal` to recreate diagnostic under the new research key. Existing receipts use inherited RHEA CryptoMethod and separate context/purpose labels; reproducibility reports, fixtures and JSON rows are also plaintext, and no key is included in the archive. No independent production cryptographic certification or public signature is implied. CPU execution only (CUDA and Torch absent; AVX2 host flag present, no custom vector kernel). No upstream repository was changed.
