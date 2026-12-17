# RHEA-QCI v0.45 — Native Polyphasic Semantic Hypothesis Generation
Zadien Labs research build | Completed 2026-12-12

## Scope and architecture
This release separates candidate discovery, structural investigation, and admission while retaining v0.44's byte-exact release archive and its entire inherited RHEA-UCM lineage. The v0.44 rulebook is refit deterministically and checked against its frozen rule digest. Native Python symbolic processing is used, with the existing ReconciledPMR gate and interpreter transitions for admitted proof roots. No transformer, embedding model, external semantic parser, or new external inference dependency was introduced. The five candidate channels are discrete heuristic categories; they are not a new physical phase model or a newly established UCM equation.

Candidate generation does not imply semantic understanding. It enumerates exact spans from source segments within the requested scope and source-prefix horizon. A proposal is (surface, source index, character start, character end, channel, rank score). Span length is bounded at 18 tokens and 240 characters; source segments over 220 tokens are skipped. Input is bounded at 256 source sentences, 128 segments, 24,000 segment characters and 2,048 question characters. Deduplicate by exact source location and retain up to 2,048 proposals. The channels are temporal, quantity, named, phrase, and broad; category priority is temporal > quantity > named > phrase > broad. They are not mutually exclusive semantic types in a linguistic sense. Rank is a search-budget heuristic, not confidence or calibrated probability.

For question content-token set Q, source segment content set S, span content set V and span size n, the implemented rank is
r = 4 |Q ∩ S| / max(1, |Q|) + P_type + B_left + B_right + 0.4 |V \ Q| / max(1, |V|) - 0.035 n.
P_type=2 for designated question/channel matches and 0 otherwise, boundary terms each 0 or .25. Stable ordering follows score then source/offset. The ranking has no independent admission authority.

The separate verifier constructs declarative cloze plans by retaining question constraints, including identified subject and predicate, morphological alternatives from inherited discovery, explicit answer slot, quantity unit, or typed phrase constraint. It verifies exact literal source projections and requires the verified answer span to occur in the bounded proposal pool. It rejects incompatible types, contradictory values, unresolved related statements, negative/modality cues, and prior conflicting/revoked authority. It uses exact source offsets, not invented or transformed answer text. Verified roots commit to scope/query/proof. Native PMR replays each source prefix and revokes both local and parent support on late contradiction; it also preserves duplicate-root and historical-scope stability. A direct invariant reverses/rescores the same pool and verifies proof unchanged, and removes the correct span to confirm non-admission. No claim of generalized logical equivalence, exhaustive linguistic analysis, or universal safety follows.

Development found a single-year interval mistake and a chronology regression from projecting leading before/after clauses. The former was corrected by requiring exact 4-digit year for explicit single-year questions; the latter by refusing to remove before/after/following constraints. One controlled role-swap label was corrected to abstention because the question's patient was not supported. These changes preceded fresh evaluation. All preceding invariants were retained, 12 new ones added. Optimization precomputes token features incrementally but preserves rank semantics.

## Held-out design
Official SQuAD 2.0 Dev public data by Rajpurkar, Jia and Liang, CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/), source https://github.com/rajpurkar/SQuAD-explorer/blob/master/dataset/dev-v2.0.json, Git blob c6fa1a89a12c90b7fbfa8f6fb437cfff27af41ca. Data modifications include deterministic sampling, overlap screening and annotated span-to-sentence mapping. Selection uses v0.44's excluded training topics; FNV1a v45:id ranking, up to 350 per class, 30 per class per topic in pool, screening against previous evaluated and training IDs/passages through normalized equality, containment or >=.92 SequenceMatcher with length/quick-ratio prefilters. 90 overlapping candidates excluded; 60 answerable and 60 unanswerable retained across 16 topics, maximum six per class/topic. Punctuation segmentation is approximate. The sample is not the full SQuAD benchmark; screening cannot prove absence of historic exposure. Sample and evaluation gate were frozen before engine lock and scoring; the new holdout was not inspected for development. Prior v0.44 holdout was now development material. Do not conflate prior-set improvement with fresh generalization.

Exact answer and annotated supporting sentence must both match, or abstain for an unanswerable query. Candidate recall requires any annotated exact surface/source-index pair among proposals, measured independently of final admission. Rank for a case is the first such candidate. The audit regenerates candidate diagnostics on the full scope/horizon independently of the verifier; it records counts, best correct rank, channels, top32 exact candidates, complete retained pool digest, generation latency and admission result. For the frozen set, the predecessor is rerun as a final-answer control. No predecessor candidate-recall comparator exists: it did not expose a comparable broad proposal pool.

## Executed measurements
| Evaluation | v0.44 | v0.45 |
|---|---:|---:|
| New controlled hypothesis cases | 16/28 | 28/28 |
| Inherited correct | 1665/2021 | 1667/2021 |
| Inherited unsupported | 0/994 | 0/994 |
| Role swaps | 192/192 | 192/192 |
| Original OPEC pair | 2/2 | 2/2 |
| Archived prose cited | 4/225 | 4/225 |
| Archived prose unsupported | 0/225 | 0/225 |
| Prior v0.44 external cited (development) | 0/60 | 2/60 |
| New v0.45 external cited (fresh) | 1/60 | 1/60 |
| New v0.45 external unsupported | 0/60 | 0/60 |

Overall 1756/2169 correct, 687/1100 answerable correct cited, 0/1069 unsupported, 0 runtime failures. Two incorrect inherited answerable responses remain. No prior correctness losses. New controls cover active object gap, role reversal, required complement, conflict, negative/modal authority, duplicate, historical/quotation scope, explicit quantity unit, typed subject, copula complement, causal slot, alternate account, and single-year guard. 87 invariants passed (75 inherited + 12 new).

| Candidate recall cutoff | Correct candidate present among 60 answerable | Recall |
|---|---:|---:|
| 32 | 33 | 55.0% |
| 128 | 41 | 68.3% |
| 512 | 49 | 81.7% |
| 1024 | 50 | 83.3% |
| 2048 | 51 | 85.0% |

Median rank of recalled answers 16. Mean raw candidates 1215.642, retained 1201.725 across 120 questions; maximum retained 2048, maximum generated 2702. Correct candidate present but not correctly admitted: 50/60 (50/51 of recalled). Nine missed by bounded span generation. Only one final correct answer, also produced by the predecessor: mortality rate of pneumonic plague, 90 to 95 percent. Fresh answerable failure reasons from final answer path: 44 unsupported grammar, 7 literal clause, 5 compositional graph, 1 dependency path unresolved, 1 conflict/no support, 1 discovery no proof, 1 successful native recursive abstraction. Candidate results show an important bottleneck in structural proof formation/admission as a combined stage; they do not determine whether every rejected candidate could safely be admitted or whether the evidence gate itself is overly restrictive. The broad enumeration baseline is intentionally simple; 85% span recall is not 85% semantic understanding, answer accuracy, or verified inference.

Predeclared gates: recall >=80%, cited answerable >=6/60, unsupported=0, inherited accuracy losses=0, control failures=0. Recall, safety, inheritance and controls passed; fresh answerability failed. Do not promote to general release or claim independent answerability improvement.

## Runtime and integrity
CPU sequential symbolic execution (no accessible CUDA device). Final mean query latency 7.348 ms overall; 7.401 ms inherited; 4.833 ms new controls; 11.605 ms archived prose; 7.047 ms fresh external. Query latency excludes separate diagnostic generation, encryption, setup, training. Standalone fresh diagnostic generation mean 5.716 ms. v0.44 mean 4.475 ms in earlier non-matched run; apparent increase cannot be treated as a controlled speed comparison. Peak memory not measured. No transformer controls rerun.

RHEACryptoMethod authenticated 2169 query receipts, 120 separately domain-bound candidate diagnostic receipts, and the inherited refitted encrypted model. Independent verification replays all records, rejecting bit tampering and wrong context. Raw public/synthetic evaluations and diagnostic metadata are supplied alongside encrypted packets for reproducibility; a pool digest commits to each full bounded pool, which can be regenerated from bundled source. The separate key is for research audit only, not production. Do not distribute the key with the archive. Existing inherited cryptographic backend (AES-GCM via cryptography, not PyCryptodome) was retained. No independent signature or confidentiality claim for included plaintext research data.

## Reproduce
Extract privately on Linux with inherited dependencies, patch utility, RAM-backed /dev/shm. Run python audit_v45.py in a separate directory to reconstruct and replay the complete archived lineage, check frozen hashes, refit rules and execute evaluation; it writes a fresh key and authenticated packets. To verify delivered evidence, place separately supplied RHEA_v45_Receipt_Key.bin in extracted directory and run python audit_v45.py --verify; it checks receipts, model and invariants. The public freeze_v45.py reconstructs the sample from the recorded pool and screening fixtures; run in scratch because it rewrites the manifest without the engine lock. Candidate data is encrypted per evaluation record rather than a monolithic payload. No repository modification. 

## Next research target
v0.46 — Native Semantic Hypothesis Investigation: measure relation-proof recall independently from proposal recall and final PMR decisions. Use a structured obligation ledger for question actor, predicate, patient/complement, quantity/type, time, scope and polarity. For each high-recall candidate construct reversible role-constrained proof paths where supported, investigate unresolved obligations recursively, and measure which proof obligations fail. Preserve abstention for unsupported paths. Freeze a new independent sample, report stage-by-stage loss, and do not lower evidence admission simply to satisfy a coverage metric.
