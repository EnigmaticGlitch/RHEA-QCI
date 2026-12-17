# RHEA v0.56 — Native Recursive Atomic Event Formation and Output Integrity
Zadien Labs • Research record • 12 December 2026

## 1. Question investigated

Does the current RHEA research implementation only ingest, or does it actually produce a response? It does produce a response. It is an evidence-bound extractive QA prototype, not a natural-language generator or conversational model. The strict prompt path in the frozen source is `clause_event_ownership.answer_prompt → semantic_context.split_prompt → inherited answer cascade → native PMR gate → {answer, citation, reason, native, trace}`. The native gate in `semantic_context.py` uses ReconciledPMR, local/parent authority, a source-bound registry admission and propagation. The actual categorical gate has observation 1, input sigma .05, and trust threshold .50; these are engineering encodings, not calibrated factual probabilities. No threshold was lowered.

Four executed prompt-level traces (see output_trace_v56.json):
1. Aster Society/gallery literal prompt produced 1931, cited source index 0.
2. Changed actor/patient produced null/null, no support roots.
3. Nested quoted “Question:” string, outside factual record and outer question produced 2002, cited source index 1.
4. Compound semicolon + conjunction prompt had no output in frozen v55. The delimiter intervention produced 1942, citation index 0. Its proof entered the native gate (not a forced gold injection); last gate trace contained exactly one equal local/parent root. The three emitted probes recorded trust .72, entropy 0, native sigma approximately .035355, open PMR, sealed state. The actor-swapped prompt had no root despite trust .87: trust alone is not answer authorization.

Of the 30 failed human-authored v55 temporal cases, all 30 had no raw aligned witnesses, empty ownership candidate timelines and zero support roots in their final result; 29 had an open no-proof route, one returned the overloaded “conflict or no support” with no literal proof. The earlier broad result is thus not caused by a disabled output function. The reason-string architecture can impede future investigation, but removing that guard did not recover these cases. Do not conflate failure to represent with factual conflict.

## 2. Alternative methods and mathematical/architectural contract

Each alternative evaluates the unchanged v55 engine first. Existing non-null answers retain priority except for the explicit output restrictions described below. Native rules are fitted for separate added structures from inherited training and separate purpose-authored seeds. The alternatives load isolated exact parent parser namespaces; no persistent or process-global modifications of the v55 grammar, rules or repository. Source analysis precedes matching the question. Each event stores original actor, predicate, patient, date and clause interval; the event partition and contextual owner are in the reconstructible witness.

Let S_i be an immutable source record, omega its contextual owner, h the query's visible prefix; E=(omega,A,P,B,D,[lo,hi),G) an event with ordered literal participants and guard state. An eligible proof requires an exact compatible role mapping, a date span D in its own event, unique partition, unambiguous categorical value across the prefix, admitted structural key and no related veto. It enters the existing PMR gate with exact witness digest; an extracted span alone is not proof. The inherited native equations and state updates are unchanged. These semantic rules are bounded algorithmic extensions to the original UCM-PMR path, not a new fundamental equation or proof of general intelligence.

Variants (cumulative unless otherwise specified):
- Delimiter: semicolon + optional following conjunction treated as one boundary; retains previous structural rulebook.
- Typed nominal: exact finite-role parsing distinguishes joint nominal span from finite event conjunction. Each conjunct must be noun-like and must lack recognized finite predicates or closed/guard terms. A joint role remains one role, never independently decomposed into separate asserted facts. A typed single-node shape has its own rulebook key (rather than inheriting compound keys).
- Qualified: additionally handles explicitly bounded comma-separated nominal descriptors (profession, building, institution, organization, facility). Removal is a temporary virtual representation only; a per-character original offset map verifies role reconstruction and retains the descriptor path. It must touch the source subject and precede the predicate. No modal/temporal/conditional supplement is stripped.
- Hard block: alternatively allows an opaque semicolon-delimited sibling to remain as an explicit unresolved node; related veto checks depend on lexical role alignment. Earlier adversarial test demonstrated that an implicit pronoun can evade that veto. Rejected despite two additional controlled successes after the targeted output guard.
- Typed route: additionally allows investigation where legacy reason is “conflict or no support” and the original literal role parser finds no literal proof, with no prior authority roots/traces. No incremental correct answers over hard block, so not retained.
- Output contract independently compares answer type and local unresolved correction evidence. For an explicit *singular year* question and multi-year span, withhold output, preserve the actual interval and authority trace in diagnostic metadata. Never arbitrarily choose an endpoint. For temporal answers, inspect same-owner explicit correction shapes after the emitted value in the same semicolon-separated claim or in immediately adjacent source, within the historical horizon. If a local deictic correction or same-predicate pronominal negation cannot be proven irrelevant, withhold the original answer, store exact hazard source interval, and do not select a new value. The result is an output-layer safety veto, not revocation of a persistent PMR root. The research engine instantiates/closes PMR per request; durable referential reconciliation across responses is still unresolved. This implementation does not claim to perform native in-place revocation of the older authority root. A fully typed authority-state API and persistent correction resolution are next targets.

### Method selection

The development comparison contains 524 cases: 155 new controls (85 positive,70 negative); 42 adversarial (15 positive,27 negative); 252 prior ownership controls; 30 exhausted human-authored failures; 22 investigator-authored questions on real source passages; 23 recovered constructed negatives. The seed set is separate (124 cases; 8 context-level contradiction examples excluded from structural fitting, because raw local candidate alignment is not final evidence adjudication). 4,216 human-labeled training cases, 36 inherited seeds and 116 new seeds = 4,368 fitting cases per refit alternative. Qualified 16 admitted keys, no observed fitting counterexample; only three human supporting source examples across two keys, other 14 keys supported by controlled seeds. Count of human support is not evidence of broad natural-language transfer.

| Method (final output contract enabled except original) | Controlled cited /85 | Controlled unsupported /70 | Adversarial correct /42 | Natural-source cited /15 | Exhausted human cited /30 |
|---|---:|---:|---:|---:|---:|
| v55 | 70 | 4 | 26 | 0 | 0 |
| output contract alone | 70 | 0 | 42 | 0 | 0 |
| delimiter | 75 | 0 | 42 | 2 | 0 |
| typed nominal | 79 | 0 | 42 | 2 | 0 |
| qualified | 83 | 0 | 42 | 2 | 0 |
| hard block | 85 | 0 | 42 | 2 | 0 |
| typed route | 85 | 0 | 42 | 2 | 0 |

All alternatives preserved 252/252 old ownership controls and 23/23 recovered negatives. The initial five-variant comparison exposed four inherited range outputs for singular-year questions. The second comparison (range contract only, 30 adversarial rows) exposed 11 further inherited unsupported answers and one *new* unsupported answer from hard block. The third comparison on expanded 42 adversarial rows tested explicit correction withholding; all 27 negatives abstained, all 15 positives emitted correctly, including historical and quoted-correction scope preservation. Four initial controlled range failures and 16 final adversarial unsupported outputs were removed. These adversarial sets are purpose-authored development fixtures, not independent evidence. Earlier comparison raw results and code snapshots are preserved. No claim that all corrections or pronouns are handled.

Selected **qualified** (strict complete partition, joint nominal, explicit apposition, delimiter, bounded output check), not hard block or typed route. Two designed positives remain unanswered rather than admitting arbitrary opaque branches. All variants achieved only the same two natural-source cases. The selected source and model, controls, comparison and human fresh fixture hashes were fixed before fresh scoring. The new output checks are deliberately fail-closed; only direct proof emits an answer, never a text similarity score.

## 3. Frozen human test protocol

Using the SQuAD1.1 (928 temporal-wh) and SQuAD2 (11,873 dev cases) cached official pools, select SHA-256 ordered eligible temporal questions containing a date annotation, one per unused passage, at most five per title/label. Exact normalized identity, containment and near-duplicate screening against earlier training/evaluations via shared five-token shingles and ratio 0.92. Unlike v55, no conjunction requirement; a broader temporal stratum. This yielded 40 answerable human-authored questions over 13 topics, and zero unused human-authored unanswerables under the filter; no invented negatives or independently held-out negative claims. Selection used labels/source shape, not model responses. The inherited full negative suite and development adversarial tests are distinct safety evidence. This is a narrow test on the same dataset family, not a wholly new domain or unconstrained language benchmark. Data attribution: Rajpurkar et al., SQuAD 1.1 and 2.0, CC BY-SA 4.0, https://rajpurkar.github.io/SQuAD-explorer/. Original source provenance is preserved in the parent research kit.

## 4. Full inherited replay and fresh result

The selected configuration was frozen before the 40 prospective human examples were scored. The original parent audit fixture enumerator was reconstructed from its exact source, and every case family, ID, question, expected value, citation annotation and accepted answers matched the frozen parent records. All 4,236 parent responses (including the OPEC 2/2, 192 actor-role swaps, nested prompts, historical prefixes, and all earlier cases) were actually re-executed and reproduced answer/citation/correctness exactly. All 4,478 development/regression rows passed the no-loss and zero-unsupported gates before the 40 fresh questions were scored. No fresh tuning.

| Evaluation | Cases | v55 cited positives | v56 cited positives | v55 unsupported | v56 unsupported |
|---|---:|---:|---:|---:|---:|
| Full inherited | 4,236 | 1,142/2,077 | 1,142/2,077 | 0/2,159 | 0/2,159 |
| New controls | 155 | 70/85 | 83/85 | 4/70 | 0/70 |
| Adversarial | 42 | 15/15 | 15/15 | 16/27 | 0/27 |
| Natural development | 22 | 0/15 | 2/15 | 0/7 | 0/7 |
| Recovered negative | 23 | N/A | N/A | 0/23 | 0/23 |
| Fresh humans | 40 | 1/40 | 1/40 | N/A | N/A |
| All | 4,518 | 1,228/2,232 | 1,243/2,232 | 20/2,286 | 0/2,286 |

3494 → 3529 correct decisions (+35; 15 additional cited positive answers and 20 avoided unsupported outputs). Zero lost correctness, zero newly erroneous positive outputs; 2 inherited answer-span mismatches remain. 15 newly proved cases all reconstruct exact source through the selected module. Correctness across these mixed, partly synthetic, cases is not a population statistic or general claim. The only fresh correctly cited answer was "December 1963" for Kenya independence, already supported by the parent. **Fresh generalization gate failed** (required at least 2 correct citations and at least one net gain). No fresh human negatives were available. No general release recommendation.

Mean inference + answer checks: parent 14.4723 ms vs selected 14.7381 ms (+1.84%); p95 48.2859 vs 49.3651 ms. Baseline measured once per case; selected latency is baseline elapsed plus incremental selected route (not an independent randomized timing comparison). Shared host, excludes fitting, crypto writes and archive reconstruction. Peak process RSS 895,480 KiB (~874.49 MiB), including reconstruction and audit buffers. CUDA and Torch unavailable, AVX2 CPU flag present but no specialized AVX2 implementation; standard Python CPU execution. No GPU speedup or resource-comparison claim.

## 5. Output contract boundaries and next research target

The observed defect is not lack of an output method; it is failure to form a semantically adequate, reconstructible event before output. Existing parser hypotheses have narrow coverage of authentic prose. A second problem is overloading absence-of-proof and conflict reason labels. The attempted re-routing provided no additional cited answer. A third defect is failure to recognize certain implicit correction/negation references despite an initial proof.

The next narrow work should separate three things:
1. A structured state model for semantic candidate formation: NO_REPRESENTATION, AMBIGUOUS, CONFLICT, PROOF_READY, AUTHORITY_REVOKED, and OUTPUT_TYPE_MISMATCH. State transitions and typed causes, not regex over human reason strings.
2. Native semantic abstraction of explicit event roles and adjuncts: learn source-bound role/verb structures from varied natural examples, preserve multiple hypotheses and require unique role/temporal support. Compare lexical morphology, exact structural composition, and bounded contextual induction separately; retain novel methods only if unseen human-authored cited-answer yield improves and all negative/regression tests pass.
3. Native response composition: distinct from extractive authority. Render only admitted semantic facts, citations and explicit uncertainty. The included responder is deterministic text formatting, not open-ended language generation. A future general response mechanism requires new independent tests for multi-fact coherence, knowledge gaps, corrections and context.

Persistent PMR deictic reference resolution must be implemented before relying on the output-local veto as general memory correction. The veto does not change prior evidence, fabricate a replacement or alter native math.

## 6. Reproduction, receipts and operational limits

The full v55 research kit (unchanged archive digest in selected_manifest_v56.json) is embedded. Extract this kit, run `python -B unpack_parent.py` from its root to reconstruct v55; the parent archive's member hashes are checked. Separate v56 receipt key belongs in v56/; optionally place the separate v55 key in v55/ to authenticate the parent model. Python 3.12, cryptography, patch, sufficient temporary memory/disk required. 

- `python -B v56/seal_diagnostics_v56.py` verifies per-case authenticated records, chunked diagnostic evidence, exact inherited outcomes and tamper rejection.
- `printf 'Context:\\nIn 1931, the Aster Society built the gallery; but in 1942, the Kiva Trust repaired the archive.\\nQuestion: When did the Kiva Trust repair the archive?\\n' | python -B v56/respond_v56.py --text` invokes the real answer API. Omit --text to receive structured answer, citation, native state and trace.
- To reproduce experiment scoring in disposable copies, `python -B v56/audit_v56.py --compare` regenerates the final development comparison and rulebooks (timing-dependent outputs must be newly frozen, not compared byte-for-byte with original manifests). A fresh run of `python -B v56/audit_v56.py` with the original frozen files first verifies their hashes, reconstructs v55 and replays inference. It writes new receipts and a new key. Note the original audit's final aggregate sealing attempted to seal an oversized diagnostics payload, and exited with ValueError *after* all 4,518 individual receipts and results were written. The bounded CryptoMethod payload check is not bypassed. The separate `seal_diagnostics_v56.py --seal` completes chunked authenticated sealing without modifying or rescoring the frozen rows; it replaces the failed aggregate step. For a rerun, preserve the original audit and scoring manifest, execute the scoring audit in a disposable copy, and invoke the chunked sealing script after its documented aggregate-limit exit. Do not delete original evidence.

The original engine, model, controls, exact frozen source artifacts and actual outputs are preserved. CryptoMethod keys are excluded from both archive and ciphertext records, delivered separately. Reports, public-source fixtures, source code and readable result JSON are plaintext for reproducibility, while decision receipts and diagnostics are authenticated/encrypted. Authentication validates internal evidence integrity, not independent factual truth or production cryptographic certification. No upstream GitHub repository modified, no pretrained NLP/LLM, transformer or embeddings used by the inference engine. 

Verified afterward: 4,518 individual authenticated decision receipts, 12 diagnostic files reconstructed from 53 authenticated chunks, two tamper/wrong-context rejection checks, exact 4,236 inherited outcomes preserved, and zero new incorrect positive outputs. The fresh generalization gate remains failed.
