# RHEA-QCI v0.51: Native Clause-Level Relational Anchoring and Argument-Boundary Differentiation

**Zadien Labs — 12 December 2026 — executed research checkpoint**

**Decision:** retain the structural extension in the research branch; do not promote it as a general-purpose prose QA improvement. The preregistered fresh-prose accuracy gate failed. All previous correct cases survived, all new development controls passed, and no unsupported answers were emitted on the evaluated negative cases. This is not a release certification.

## Executed results

| Suite | Exact cited / answerable | Unsupported / unanswerable | Correct / total |
|---|---:|---:|---:|
| Inherited regressions | 809/1511 | 0/1478 | 2287/2989 |
| New clause controls | 42/42 | 0/60 | 102/102 |
| New SQuAD 1.1 human-answerable | 1/60 | — | 1/60 |
| Constructed mismatched contexts | — | 0/60 | 60/60 |
| Unused SQuAD 2.0 remainder | 0/3 | 0/5 | 5/8 |
| All | 852/1616 | 0/1603 | 2455/3219 |

The OPEC diagnostic passes both original and changed-actor cases, and all 192 active/passive role-swap questions pass (96 supported and 96 unsupported). All 170 recorded invariant checks pass. The 2,989-case pre-holdout gate found zero regressions. The v0.50 comparator passed 54/102 new controls, including 0/42 exact cited positives and six unsupported and three incorrect positive answers; v0.51 passed 102/102. On the 128-row independent v0.51 set the comparator and extension have identical results (66/128 correct overall, 1/63 exact cited). The fresh answerable accuracy is 1.59%; 100% literal candidate visibility is not evidence of understanding. The preregistered threshold of six exact cited human-answerable results was not reached. The other gate conditions were satisfied.

Five inherited wrong/missing results were repaired: Germany's longest river (The Rhine), founder of the Office of Western Medicine (Jesus the Interpreter), death of Zhu Shijie (1314), relocation of Sigismund III Vasa's court to Warsaw (1596), and Victorian public schools by August 2010 (1,548). These are reused development cases, not independent improvements. Two inherited errors remain on answerable questions: 'three' instead of 'three museums' for the Harvard Art Museums count, and 'a commune (gmina)' instead of 'a commune' for Poland's territorial division. Exact-match errors are not necessarily factual falsehoods. 

Measured mean inference time 11.106 ms, p95 40.1042 ms; peak process RSS 554,292 KiB (541.30 MiB). No controlled contemporaneous latency advantage is claimed. The new module generated 47 admitted clause proofs and nine clause revocations across the evaluation. All 3,219 result receipts and 848 candidate-diagnostic receipts authenticated and replayed; the encrypted learned model authenticated, and tamper/wrong-context rejection checks passed. No claim of production cryptographic assurance follows.

## Failure localization

The 63 newly tested human-authored answerable cases divide into mutually exclusive failure stages of the new clause path:

| Stage | Cases |
|---|---:|
| Literal annotated span visible | 63/63 |
| No supported question plan | 38 |
| Plan exists but zero compatible frame candidates enumerated | 13 |
| Frame candidates exist but no relational match | 11 |
| Exact relational match | 1 |

The one matching case ('When was the soundtrack for series 5 released?') was already answered by the inherited path; zero net fresh-prose recoveries. The 38 unplanned questions include date-range, money, transformation target, superlative and region constructions. The 13 zero-frame cases include indirect reference, compound actions, and sentential complements. The 11 binding failures include passive locative attachment, availability, event paraphrase and named hotel description. These examples identify testable research hypotheses; stage counters alone do not prove the exact linguistic cause of each failure. The 62 missed positives abstained. The repair priority is native operator/argument induction and controlled compositional question-plan construction, then source-frame construction and role binding, not a lower trust threshold or broader candidate retrieval. Preserve the existing architectural gate and evaluate on genuinely new passages after any tuning on these diagnostic examples.

Before exposing fresh cases, an inherited compound-record conflict exposed unauthorized fusion of separate assertions; this was fixed by blocking cross-statement role binding. Coordinated dates exposed inherited fragment answers; incomplete coordinated-date residue and cross-finite-clause binding are now rejected. Three compound-record controls and six coordination controls were added; the final manifest was re-locked before evaluating the new cases. The 102 controls are development tests.

Lexical induction produced 8 matches across 4,238 labeled examples (1,224 planned), zero positive substitution keys, one negative key, and zero newly admitted lexical rules. The inherited relational book remains in place. No learned synonym coverage expansion was demonstrated.

## Architecture and native mathematical interface

The byte-identical v0.50 archive is contained in this package and verified by SHA-256. The audit reconstructs the inherited RHEA interpreter and PMR hierarchy in ephemeral RAM-backed temporary space when available. The new clause module is standard-library deterministic symbolic Python. No transformer, embedding model, statistical dependency parser, or external LLM is used in inference. The inherited UCM recurrence, trust threshold, PMR hierarchy, runtime-relativity model, and cryptographic substrate are unchanged. The added grammar is an explicitly authored semantic ingress extension, not an additional canonical UCM equation.

The new input representation is a source-offset clause graph. A claim C=(i,a,b,scope,kind) identifies a contiguous region of immutable source sentence S_i, with the inherited contextual ownership tuple. Each clause view V=(l,r,path,temporal,cause,means,antecedent) is a bounded subregion of C. The path encodes its source-parent boundaries, and optional explicit adjunct and antecedent slots record original offsets, not reconstructed text. Decomposition depth is bounded to three. A factual temporal child is exposed only under a past finite matrix assertion with no detected conditional, negative, modal, reported or hypothetical envelope. Supplementary relative clauses may inherit a directly adjacent explicit named antecedent; the antecedent is retained as an offset pair. Temporal, directional and causal roles are never assigned merely from word proximity.

A candidate frame F=(operator,V,{role -> (l,r)}) binds actor, subject, predicate, patient, origin, destination, temporal qualifier, quantity/category and other bounded slots to exact source spans. Grammar enumerates finite-position candidates and explicit active, passive, copula, prepositional, count, and biographical patterns. Each value is literally S_i[l:r]. A question plan fixes requested roles. All required argument positions, direction, date constraints, and the limited morphological predicate compatibility must match; no numeric lexical-overlap score authorizes a proof. The lexical equivalence experiment proposes a directional one-token descriptor substitution only inside an otherwise identical description with at least four words. Admission requires three distinct positive sources, anchors and answers, no wrong labeled match, and inherited PMR admission. No general synonym list was inserted. Training data are the original 4,216 natural examples plus 22 prior synthetic cases; the 228 v0.50 structural training items are used only for refitting the unchanged inherited relational book.

Named actor decomposition distinguishes a lower-case explicit profession descriptor from a subsequent proper-name phrase, retaining both the full actor offsets and the name subspan. Honorifics and ranks are not globally discarded. The only inherited-answer replacement is a same-source exact title/name contraction verified by the new proof path. A narrow coordinated-date fragment veto is also applied; other existing outputs are preserved. Human biographical notation is limited to a recognized human-profession descriptor, proper name, two four-digit years separated by a range dash, a plausible increasing lifespan not exceeding 125 years, and a subsequent detected past predicate. This is a bounded convention, not universal interpretation of parenthesized dates. Counts within a list are tied to each explicit category; a late count of a separate category is not a contradiction to the requested category.

For prefix h, let W_h denote matched witnesses with source indices <h and exact requested role compatibility, within the same inherited scope. Let B_h denote related unmatched/opaque claim sources. The selected witness exists only if |{normalized(w.value) : w in W_h}|=1 and B_h is empty, and the span exists in the inherited 2,048-candidate budget. A source role's query binding and the complete frame/path and owner are hashed into the support identity. The native semantic_context.gate admits categorical structural support using the existing observation 1.0 and sigma 0.05 encoding. The original PMR trust, open-state and freshness controls precede parent propagation. Later conflicting evidence can remove local and parent roots. Duplicate equal support chooses the earliest recorded witness, without accumulating duplicate roots. Historical prefixes are queried with the original horizon semantics; the full ranked candidate list is filtered by prefix, rather than recomputing all scores for streaming equivalence.

All newly generated witness offsets are exact and the witness reconstruction regenerates frame and query binding from immutable source and verifies the digest and owner. The implementation deliberately bounds inference to 1,024 candidate frames per query; other unparsed discourse structures abstain. These syntactic and contextual checks are evidence validation, not independent verification of the real-world accuracy of a passage. The system is a bounded research semantic engine, not a general language understanding model.

## Independent evaluation design and limitations

The original SQuAD 2.0 development pool was essentially exhausted: full-source screening against every prior frozen set and training passage left only three answerable and five unanswerable questions from one topic. The official SQuAD 2.0 train file could not be retrieved through the GitHub tool (transport closed on the large file). The new test therefore uses 60 original human-authored SQuAD 1.1 answerable questions from 60 distinct passages, across 15 topics. Each is screened for passage overlap with earlier training and evaluation, using normalized equality, containment and near-duplicate similarity as in prior work. The deterministic pool contains 2,000 candidates selected by FNV1a ordering, then SHA-256 ID ordering. SQuAD 1.1 is not a different corpus family; it provides unused passages from the same Wikipedia-derived source. 

Sixty synthetic cross-topic context mismatches pair those original questions with another sampled article's passage. They are selected deterministically with different titles, absence of all annotated answer strings, and at most one shared content query word with at least two missing. Their labels are constructed attribution/support tests; they are not human-authored plausible unanswerables or an equivalent replacement for the original SQuAD 2.0 negative benchmark. They are likely easier, and lexical screening is not a proof of semantic impossibility. The remaining eight genuine SQuAD 2.0 questions form a separately reported subgroup. The new benchmark has 128 rows overall. Source, holdout, engine and control digests and the new (empty) lexical rulebook were locked before inference on this benchmark. No holdout-based engine tuning was performed.

Scoring for answerable cases requires an exact annotated answer plus the annotated supporting sentence. Correct abstention on unsupported cases is separate. The gate requires at least six correct cited answers on the 60 SQuAD 1.1 positives, at least 80% literal candidate recall, no unsupported answers across the fresh negatives, no inherited correctness losses, and no targeted-control failures. Neither repeated development nor controlled tests establish out-of-distribution QA performance.

Data attribution: Stanford Question Answering Dataset, Rajpurkar et al., SQuAD 1.1 and SQuAD 2.0 under CC BY-SA 4.0, https://rajpurkar.github.io/SQuAD-explorer/ . Pinned source blobs: e9a3f913ad1468ebe105b891334ca7b0bc0e2510 (dev-v1.1.json), c6fa1a89a12c90b7fbfa8f6fb437cfff27af41ca (dev-v2.0.json). The adapted samples, offsets, labels and diagnostics retain that attribution. Derived negative contexts are explicitly marked in external_holdout_v51.json.

## Reproduction and integrity

Extract the archive in a private Linux directory with Python 3.12, cryptography, patch, and writable temporary space. Place the separately delivered dedicated v0.51 receipt key alongside audit_v51.py. Run:

    python -B audit_v51.py --verify
    python summarize_v51.py

To refit and rerun all suites use a disposable extracted copy and run python -B audit_v51.py, which writes fresh encrypted audit packets and a new receipt key. The original parent archive was not changed. The new frozen data and model hashes are recorded in external_manifest_v51.json. freeze_v51.py is the deterministic selection transform and may be rerun in a disposable directory; the engine and rulebook hashes must then be re-locked to the chosen engine before scoring. The public-source research fixtures and result tables are plaintext for reproducibility, and the audit evidence and model are also preserved as authenticated ciphertext via the inherited RHEA CryptoMethod. The dedicated synthetic/public research audit key is provided separately, not embedded in the kit. This is not a cryptographic certification or public authorship signature.

CUDA and Torch were not available in the execution host. The native interpreter and bounded scanner use CPU; AVX2 is available where host libraries use it, but no bespoke AVX2 kernel or GPU acceleration is benchmarked. Inference latency includes inherited answer computation and added proof processing, excludes the separate shadow diagnostics, training and receipt seal/write time, and is shared-host timing. Peak memory is the process RSS, including archive and audit buffers. No source repository was modified.
