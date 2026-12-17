# RHEA-QCI v0.49 | Native Contextual Evidence Differentiation
Zadien Labs research build • 12 December 2026

## Decision

The evidence-access repair passes the identified developmental defect and independent visibility target. The broader general factual-answering gate fails. Keep this build in research. Its new lexical pool recovers every missing span from the v0.48 diagnosis and all 60 annotated spans in the new sample; no inherited correct answer was lost. The new proof route did not produce a fresh prose answer, so this milestone must not be interpreted as general semantic resolution.

| Set | Legacy span recall | v0.49 visibility recall |
|---|---:|---:|
| v0.45 prose | 51/60 | 60/60 |
| v0.46 prose | 53/60 | 60/60 |
| v0.47 prose | 57/60 | 59/60 |
| v0.48 prose (defect development) | 53/60 | 60/60 |
| v0.49 prose (fresh) | 50/60 | 60/60 |
| Combined (repeated development and fresh) | 264/300 | 299/300 |

No annotated answer/citation pair retained by the old candidate pool disappeared from the new pool in these 300 answerable questions. The single remaining missed span on the earlier v0.47 set is Charles Darwin within the possessive token Darwin's. The tokenizer retains the possessive as one token, so the annotated name cuts its boundary. No post-evaluation engine change was made. Ranking changed. Top-32 recall is reported separately in summary_v49.json (v0.49 fresh 33/60 to 35/60). The legacy generator remains active and unchanged in inherited proof pathways.

| Query score | v0.48 | v0.49 |
|---|---:|---:|
| Targeted controls (45 comparable) | 32/45 | 45/45 |
| Exact cited answers (22 answerable controls) | 11/22 | 22/22 |
| Unsupported answers (23 unanswerable controls) | 2/23 | 0/23 |
| New additional prompt controls | not compared | 4/4 |
| v0.48 prose (development) cited | 1/60 | 1/60 |
| Fresh v0.49 prose cited | 0/60 | 0/60 |
| Fresh unsupported | 0/60 | 0/60 |

On the narrow additional controls, the original abstraction path sometimes projected a record's present value into a historical question and overlooked a later related opaque claim. The new path enforces tense and revokes support when that additional evidence is opaque. Explicit approximate amounts and ranges are legitimate qualified values and are kept intact. The additional tests distinguish attribution, quote-contained commands, quoted names, exact monetary units, duplicate support and historical horizons.

Across 2,812 cases, 2,164 were correct, including 773/1,421 exact cited answers and 1,391/1,391 abstentions on unanswerable inputs. Two incorrect nonempty responses remain on answerable inputs from earlier sets. Zero inherited correctness losses were measured across 2,643 previous cases. The original OPEC pair and all 192 role-swap questions passed. All 137 invariant checks passed. Repeated development and synthetic control results must not be treated as an independent estimate of general QA ability.

All 2,812 ordered query receipts, 600 candidate diagnostic receipts and the sealed model authenticated; altered ciphertext and wrong context were rejected. Mean query latency was 9.339 ms overall (p95 32.996 ms), and 10.767 ms on fresh prose (p95 35.565 ms). Entire process peak RSS was 427,044 KiB (approximately 417 MiB). These are shared-host timings.

The next justified target is native recursive relational induction. The 60/60 fresh span recall and zero cited answers demonstrate the continued absence of a reliable bridge from available literal candidates to contextual relational proof. Further work needs to learn and verify predicate and argument structure in embedded and paraphrased prose, under the already established ownership and PMR safety constraints.

## Architecture and mathematics

This research build preserves the byte-identical v0.48 parent archive and the inherited native RHEA interpreter, language primitives, PMR reconciliation, and rulebook. The new module contextual_evidence.py uses standard-library character and token scanning and the original native hypothesis tokenization and ranking functions. No external semantic parser or trained language model was introduced. The old candidate generator is retained unchanged for prior evidence digests and inference. The new visibility pool is independent and is consumed by the new narrow proof path. Both pools are measured side by side.

Let source records be immutable strings S_i and let span z=(i,a,b) satisfy 0 <= a < b <= |S_i|. Its literal value is exactly S_i[a:b]. A quotation tree records open/close boundaries, parent quote, closed state, kind, and owner tuple. An explicit full attribution adds a speaker to its parent owner tuple, with depth limited to eight. Unclassified, malformed or unattributed quote regions remain opaque. Internal apostrophes within words are treated as lexical characters. This permits exact typographic possessives such as Arden’s. Explicit naming statements can identify a quoted string as a mention without authorizing assertions inside that string. A narrow top-level semicolon rule distinguishes complete attributed clauses from independently expressed monetary assertions. Other compound quote-bearing regions remain opaque. This is not a general quotation parser or a complete natural-language discourse graph.

The lexical pool uses the inherited polyphasic ranking scheme with an explicit monetary channel and accepts a leading currency symbol adjacent to a number. Every retained candidate includes source offsets, intersecting quote ownership records, containing claim regions, and a visibility-only marker. The character sequence is never rewritten. A source span may cross ownership boundaries or belong to an unknown quotation and still remain visible. Visibility grants no authorization. All retained spans are checked against exact original character offsets.

A limited proof compiler binds explicit currency attributes and quoted labels using complete narrow source assertions. It requires the requested entity and relation, exact copula tense and compatible scope. Amount qualifiers, such as approximately, and stated ranges are kept in the literal answer. Evidence includes the original source digest, exact span, claim region, owner, entity, relation, tense and reversible source fragments. Reconstruction regenerates the claim ownership and proof and compares its digest. Source, owner and value tampering are rejected by the tested witness checks. A direct typed monetary assertion can correct the inherited abstraction result if tense or later related opaque evidence makes it inadmissible. Existing protected conflict and revoked-support paths are retained. No ranking score becomes a structural observation.

For a prefix h, let W(h) be the scoped, typed, exactly reconstructible witnesses whose source index precedes h. Let B(h) denote related opaque or incompatible assertions in this scope. Define V(h) as the distinct normalized witness values. Admission requires |V(h)|=1, B(h) empty, and the selected earliest witness retained within the 2,048-candidate budget. Proof identity binds scope, query, complete witness and source provenance. Equal repeated support selects the same earliest root. The original semantic_context.gate constructs the native ReconciledPMR local and parent nodes, admits categorical structural support using observation 1.0 and sigma 0.05, calculates trust, and propagates or removes roots through the inherited transaction/regulation mechanism. The query-specific reconciliation preserves historical prefix and late correction behavior. No changes were made to the UCM recurrence, trust threshold, runtime-relativity mathematics or memory substrate. The structural support encoding remains conditional on reliable semantic proof.

The candidate enumeration repair recovers the seven previously absent annotated spans but does not imply their questions are answerable through the new proof paths. The root cause audit identified the remaining 52 cases with available spans and no verified relational proof. That broader problem requires further relational abstraction. Formulaic label and amount rules represent a bounded first correction. The implementation does not independently validate the truth of the underlying source or learn general predicate semantics.

## Evaluation

The 45 explicit context/amount controls cover exact and qualified amounts, role and tense changes, quoted names, attribution, nested scope, wrong speaker, quoted directives, opaque context, late conflict, duplicates, and historical views. Four prompt-envelope tests additionally exercise embedded question delimiters and nested scope. Development expected values for approximate and ranged amounts deliberately keep the stated qualification, rather than enforce an unsupported requirement for exact singular values. All previously correct answers and abstentions are retained as regressions. The previously frozen v0.48 set was used only as development evidence for the candidate defect repair.

The independent evaluation is a new 60-answerable/60-unanswerable sample from the existing deterministic v0.48 source pool. FNV-1a ranking selected the original 1,500/class pool from the 17 v0.44 evaluation topics. SHA-256 v49-prefixed ID ordering and exclusions for earlier evaluation/training IDs and normalized passage overlap (equality, containment, and SequenceMatcher >=0.92 within the specified length window) generated the 120 final cases across 16 topics, with at most six per class per topic. The screening excluded 1,636 overlapping candidates. Source and semantic engine digests were frozen before scoring. The retained benchmark gate includes the earlier minimum six correct cited answers, zero unsupported answers, no inherited losses and zero control failures. The independent visibility target requires at least 80% candidate recall, while the fixed v0.48 development sample requires 100%. The evaluation shares the same public corpus as previous versions. It is not a cross-corpus or general factual QA validation.

Data attribution: Rajpurkar, Jia and Liang, SQuAD 2.0, https://rajpurkar.github.io/SQuAD-explorer/ . Pinned source Git blob c6fa1a89a12c90b7fbfa8f6fb437cfff27af41ca at https://github.com/rajpurkar/SQuAD-explorer/blob/master/dataset/dev-v2.0.json . Derived research data under CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). Adaptations include sampling, segmentation, citation alignment, ownership maps, and diagnostic scoring.

## Reproduction

Use a private Linux directory with Python 3.12, cryptography, patch and writable temporary space. Extract the kit and place its separately provided v0.49 receipt key beside audit_v49.py. Run python -B audit_v49.py --verify to authenticate the ordered query and candidate diagnostic packets and sealed model, test alteration and wrong-context rejection, and recheck invariants. Run python summarize_v49.py to recompute counts and latency statistics. For a full independent refit/replay, run python -B audit_v49.py in a disposable copy because it overwrites generated evidence and creates a new key. The sample may be reconstructed with freeze_v49.py only in a disposable directory; the manifest must then be locked to the chosen engine before evaluation. The original parent archive is included unchanged. Older audit keys remain separate. The new kit contains plaintext fixtures and research results for reproducibility and encrypted receipt packets for integrity checking. The key must be kept private. No source repository was changed.

CUDA was unavailable. The bounded symbolic scanner and native interpreter ran on CPU. Query timers include the new narrow inference branch and prior query execution; independent shadow enumeration on each external example, training, initialization and encrypted receipt writes are excluded. Peak process RSS includes archive and audit buffers, so it is not model-only memory. No matched baseline speed improvement is claimed.
