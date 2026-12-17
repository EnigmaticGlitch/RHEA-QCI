# RHEA-QCI v0.50 | Native Recursive Relational Induction
Zadien Labs research build • 12 December 2026

## Decision

Keep v0.50 as a research build. The new atomic and recursive relational mechanisms pass the targeted controls and inherited regression suite. The independent prose gate fails: no newly frozen answerable case received an exact cited answer. No engine adjustment was made after scoring the fresh set.

| Metric | v0.49 comparator | v0.50 |
|---|---:|---:|
| New relational controls correct | 38/57 | 57/57 |
| New controls exactly cited | 13/30 | 30/30 |
| New controls unsupported | 2/27 | 0/27 |
| Dependent join controls correct | 4/6 | 6/6 |
| Previous v0.49 external prose exactly cited | 0/60 | 1/60 |
| Fresh v0.50 external prose exactly cited | 0/60 | 0/60 |
| Fresh v0.50 unsupported | 0/60 | 0/60 |

The complete replay produced 2,282/2,989 correct outcomes: 804/1,511 exact cited answers and 1,478/1,478 correct abstentions. Three incorrect nonempty responses remain on answerable inputs. No inherited correct result was lost across the 2,812 v0.49 cases; one previously missed exact answer (University of Warsaw, established in 1816) was recovered from the prior evaluated prose. The original OPEC diagnostic (2/2) and 192/192 role-swap tests remain correct. All 155 invariant checks passed, including 18 new relational checks.

The fit considered 4,466 examples. It planned 1,403 queries and found source matches in 203 examples; 31 positive atomic rule schemas were proposed. Of these, 28 passed diversity and native PMR admission, one was quarantined because a labeled counterexample contradicted the schema, and two failed diversity thresholds. One additional recursive composition rule was learned from six synthetic examples. Of the 29 admitted rules, only three have any natural-corpus training support, and none are corpus-only. The rules therefore demonstrate constrained structural transfer, not general semantic learning. The 57 new controls contain 15 accepted new atomic relational proofs and two accepted recursive proofs, with no external language model or parser.

## Failure localization

| Answerable frozen prose | Old candidate recall | v0.49 candidate visibility | v0.50 visibility | v0.50 query plan | Raw match | Gold bound |
|---|---:|---:|---:|---:|---:|---:|
| v0.45 | 51/60 | 60/60 | 60/60 | 12 | 1 | 1 |
| v0.46 | 53/60 | 60/60 | 60/60 | 19 | 1 | 0 |
| v0.47 | 57/60 | 59/60 | 60/60 | 12 | 0 | 0 |
| v0.48 | 53/60 | 60/60 | 60/60 | 21 | 1 | 0 |
| v0.49 | 50/60 | 60/60 | 60/60 | 15 | 1 | 1 |
| v0.50 fresh | 56/60 | 60/60 | 60/60 | 18 | 0 | 0 |

The possessive-name boundary repair recovers the remaining missing inherited span (Charles Darwin), bringing total visibility to 360/360 across the six repeated-and-fresh prose sets. Candidate visibility is a necessary condition, not relational evidence.

On fresh prose, 42/60 answerable queries produced no new atomic plan and the remaining 18 produced no full source match. Thus the bottleneck lies before learned-rule binding or PMR admission. Manual post-score inspection identified questions whose answer is expressed as an embedded temporal clause (the 1596 move of King Sigismund III Vasa's court), a parenthesized lifespan (Zhu Shijie's death), role and title boundaries (Jesus the Interpreter), and nonidentical descriptors (developing nations vs developing countries). These examples illustrate distinct unresolved structures; no equivalence mapping was inserted after the holdout. One fresh nonempty output came from inherited native discovery and overextended the annotated person span to include a professional descriptor. It was counted wrong under exact answer-and-citation scoring; the comparator produced the same error.

The data justify the next target: native clause-level relational anchoring and argument-boundary differentiation, including embedded clauses and carefully supervised nonidentical predicates/arguments. A broader rulebook alone will not help when no source relation is proposed. Continue preserving separate visibility, query plan, source frame, learned compatibility, and PMR admission stages so this failure can be localized rather than masked by abstention.

All 2,989 encrypted query receipts and 720 candidate diagnostic receipts authenticated and replayed (3,709 total), as did the sealed rulebook. Altered ciphertext and wrong-context replay were rejected. Mean query latency was 10.450 ms (p95 36.876 ms); on fresh prose it was 19.763 ms (p95 82.566 ms). Peak process RSS was 482,024 KiB (~471 MiB). No matched latency improvement is asserted. The generalization gate (>=6/60 cited) fails; the four other gate conditions pass.
## Native architecture

The original v0.49 research archive is embedded byte-for-byte. The audit reconstructs the archived native interpreter and PMR hierarchy in ephemeral RAM-backed space when available. The added module uses Python character and token operations, inherited lexical channels, contextual ownership graph and original native proof gate. No transformer, embeddings, statistical parser, external LLM or external NLP dependency is used. The inherited recurrence, trust, temporal regulation and PMR equations remain unchanged. This is an extension to the research semantic ingress; the new handwritten grammar is not a canonical UCM equation.

A question is decomposed into a tuple q=(operator, subject, predicate, tail, answer_type, tense). A source relation proposes a frame containing an operator, subject and predicate bindings, literal value and exact citation offsets, scope tuple, source digest, containing claim and reversible decomposition path. The grammar defines candidate operators; learning decides which operator pairs may be activated from supervised examples. It does not autonomously discover arbitrary grammar. Morphology uses a limited inflection table, not a global synonym replacement system. Lexical (non-morphological) predicate transitions require three independent corpus examples; none meets that requirement here. Structural grammar includes active/passive agent, time and object roles; apposition; descriptors; labels; location; attributes and count.

Source decomposition is depth-bounded to two successive grammatical adjunct reductions. Each reduction keeps the literal source offset and path. The inherited quote ownership graph controls the source's speaker scope. The value is the exact substring S_i[a:b], never regenerated. Candidate enumeration adds explicit apostrophe-s boundaries without granting authority to those substrings.

For each proposed rule key K=(query operator, source operator, morphology/structural/lexical relation, optional literal predicate pair), P_K contains distinct source digests of correct labeled bindings; N_K contains labeled incorrect bindings. A rule requires at least three distinct sources, three distinct argument anchors and three distinct answer values, and generalized morphology requires at least two predicates. Lexical transitions additionally require three natural corpus supports. N_K must be empty; this is a training veto, not a proof of semantic universality. Eligible keys must be admitted through native PMR on a bounded witness set. The rule ledger records supporting example IDs and distinct anchor/predicate counts. The old v0.44 book is independently refitted and kept unchanged.

For each temporal prefix h, let W_h be the admitted, scoped witnesses with source index <h. Related opaque or unmatched claims B_h revoke admission. If the set V_h of distinct normalized answer values has cardinality exactly one and B_h is empty, choose the earliest exact witness retained within the 2,048-candidate bound. The PMR support key hashes the scope, question, relation witness and original source. Duplicate support binds the same earliest root. A later competing witness or denied claim removes local and propagated roots. A previous historical query remains reconstructible. Prefix-specific veto is computed on evidence available at that prefix. These checks enforce structural constraints, not the real-world truth of the source.

Second-order composition is learned after atomic operator admission. For a bounded relative query “Who P the T that R in D?”, backwards binding identifies exact named entities explicitly ending in type T and occurring in a matching temporal source frame. The same rulebook solves “When did entity R?” and checks equality to D. A unique resolved entity permits a second atomic query “Who P entity?”. Both branches must be verified in the same scope and prefix and cite different source records. A join rule is admitted only with three or more diverse anchors and answer values, no labeled contradiction, and native PMR admission. The final proof contains both witnesses and the support-key digest; its primary citation is the terminal source and its anchor is the antecedent source. A later competing entity or denial invalidates the derived root in the tested examples. The implementation has one dependent join, a bounded set of 12 candidate names, and no unrestricted graph traversal or generalized compositional logic.

Native PMR calculates trust and reconciles local/parent roots with the inherited semantic_context.gate. As before, conditional structural support uses observation 1.0 and sigma 0.05; propagation requires trust >=0.50, an open PMR state and freshness. These diagnostic encodings are not calibrated probabilities. Nothing changes the inherited UCM dynamics, runtime-relativity model or persistent memory implementation. Two narrow proof vetoes address an inherited find/found homograph error and a historical location projection into a present question. They require the prior citation itself to exhibit the incompatible frame.

## Evaluation and limitations

Training consists of 4,216 natural-corpus examples and 22 prior synthetic examples, plus 228 newly authored structural training cases. Targeted tests are distinct by construction (different entities and predicate combinations). New synthetic controls are development tests, not independent natural-language benchmarks. The training corpus previously used for v0.44 comes from SQuAD 2.0.

The independent new test has 60 answerable and 60 unanswerable questions from 12 topics. It uses the full 17 excluded-topic source pool because the earlier 1,500/class pool was depleted. Deterministic SHA-256 ordering over v50-prefixed IDs, exact ID screening, equality/containment/near-duplicate normalized passage screening against prior tests and training, and six-per-class/topic limit selected the new test. The source pool, cases, engine, seed examples, targeted control fixture and learned rulebook digests were locked before scoring the new test. It is a same-corpus, passage-screened rather than cross-corpus benchmark. Related topics may overlap with prior evaluations, and overlap screening is not a formal guarantee of semantic independence. The gate is >=6 exact cited answers of 60, 0 unsupported of 60, >=80% candidate recall, 0 inherited correctness losses and 0 new control failures. Exact matching uses the annotated answer and sentence; correct abstention is separate. No post-holdout engine tuning occurred.

Limitations include bounded grammatical patterns, a small manually specified operator vocabulary, dependence on synthetic structural supervision, limited lexical evidence, lack of calibrated confidence and absence of a proof of universal safety. The join cannot reason over arbitrary chains, time intervals, unresolved coreference, uncertain alternative candidates or open-world identity. It is a single bounded join through two independently scoped atomic proof branches. An unrelated but lexically overlapping opaque claim can veto a valid answer. The full-horizon rank list is filtered by prefix rather than recalculated for each prefix; this is not equivalent to unrestricted streaming inference. Do not release generally merely because the controlled cases pass.

Data attribution: SQuAD 2.0, Pranav Rajpurkar, Robin Jia and Percy Liang, https://rajpurkar.github.io/SQuAD-explorer/ . Pinned Git blob c6fa1a89a12c90b7fbfa8f6fb437cfff27af41ca at https://github.com/rajpurkar/SQuAD-explorer/blob/master/dataset/dev-v2.0.json . Data derivatives are under CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). Adaptations include sampling, sentence segmentation, citation alignment, diagnostics and scoring.

## Reproduction

Use Python 3.12 on Linux with cryptography, patch, and writable temporary space. Extract the kit, place the separate dedicated audit receipt key next to audit_v50.py, then run:

    python -B audit_v50.py --verify
    python summarize_v50.py

For full refit and evaluation, use a disposable extracted copy and run python -B audit_v50.py. It creates fresh encrypted receipt packets and a new audit key, so do not overwrite the delivered evidence. The freeze manifest records code, fixture and rulebook hashes. freeze_v50.py may reconstruct the sample in a disposable directory, but rewrites the manifest and must be followed by re-locking the frozen hashes if used for a fresh run. The embedded parent archive is original. No repository was changed.

The kit contains plaintext public-source fixtures, rule metadata and research results for inspection, plus authenticated ciphertext receipts and a sealed rulebook using the existing RHEA CryptoMethod. The key is delivered separately, must be kept private, and is for this synthetic/public research audit only. This is not a cryptographic certification or public attribution signature. CUDA and Torch were absent; the CPU symbolic path ran with AVX2 available on the host but no new AVX2-specific kernel. GPU/vector acceleration was not benchmarked. Query latency includes inherited and new inference, but excludes independent shadow diagnostics, training and receipt encryption/write time. Peak RSS includes all audit/archive buffers. Shared-host measurements do not establish improved throughput.
