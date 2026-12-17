# RHEA-QCI v0.43 — Native Recursive Semantic Abstraction
Zadien Labs research build | 2026-12-10

## Research objective
Recover useful answerability from complex question/source structures without weakening v0.42's scope, identity, contradiction, role, or historical controls. Preserve the v0.42 ZIP byte-for-byte and run its actual captured native RHEA-UCM runtime. This version is a research extension, not a new fundamental UCM equation or proof of general intelligence.

## Implementation and mathematics
Question reference expressions are typed bounded trees: R := Literal(s) | Attribute(k,R). Recursive evaluation resolves a parent identity and then an explicit relation k against that identity. A candidate proof is (value, source index, start, end, relation, subject). The tree yields a terminal proof and ordered dependency proofs only if each level has exactly one normalized candidate value and no relevant contradictory or opaque evidence. Maximum reference depth 4, up to 128 scoped segments, 256 source records, bounded projections. Projection recursively removes explicitly delimited main-clause adjuncts, without promoting embedded clauses to independent assertions. Additional finite structural relations: definition, inverse copula, abbreviation, attribute, directly stated role-title prefix (not a relational phrase). Prior discovery frames are reused for projected active/passive queries. No external inference, parser, embeddings, neural weights or lexical scoring.

For evidence prefix h and scope S, let V(k,s,S,h) = {norm(v): a supported literal proof of k(s,v) occurs in S at or before h}. A recursive edge succeeds iff |V|=1 and relevant veto set B=empty. The trace retains each edge's provenance; terminal and anchor source offsets must match original text exactly. The selected proof key commits to scope, query, terminal and dependencies. Query-time prefix evaluation creates an actual native ReconciledPMR root and propagates to its parent via inherited semantic_context.gate. When a dependency becomes ambiguous, the prior root is revoked at both levels. Duplicate evidence does not add roots; historical horizons replay prior support. The existing UCM trust/PMR state updates are unchanged, not replaced by the cardinality gate. Prior positive decisions and previously revoked/explicitly governed hypotheses retain authority. Explicit correction/alias protocols remain inherited.

No external language-processing dependencies. Inherited cryptography backend used to authenticate/seal audit records, not PyCryptodome. CPU sequential symbolic execution (no accessible CUDA device); no claim of GPU acceleration or distributed persistence. Native in this context means actual inherited RHEA engine and native Python symbolic operations, not a proof that every interpreter dependency is RHEA-authored.

## Executed evaluation
Prior inherited totals use saved v0.42 execution; v0.42 directly rerun for new controls and external questions. Exact answer AND annotated supporting source index, or abstention for unanswerable questions. For external data, any exact annotated answer paired with its annotated sentence is acceptable.

| Evaluation | v0.42 | v0.43 |
|---|---:|---:|
| New abstraction controls | 16/30 | 30/30 |
| Inherited cases correct | 1443/1684 | 1448/1684 |
| Actor swap questions | 192/192 | 192/192 |
| Original OPEC | 2/2 | 2/2 |
| Archived answerable prose | 3/225 | 4/225 |
| Archived unsupported | 0/225 | 0/225 |
| Earlier external correct cited | 0/7 | 0/7 |
| Earlier external unsupported | 0/5 | 0/5 |
| v0.42 external correct cited (now development) | 0/8 | 4/8 |
| v0.42 external unsupported (now development) | 0/15 | 0/15 |
| New external correct cited | 0/60 | 0/60 |
| New external unsupported | 0/60 | 0/60 |

Overall 1538/1834 correct, 644/940 answerable correct cited, 0/894 unsupported, zero runtime failures. Aggregate is dominated by engineered controls and abstentions; it is not a general comprehension measure. Five inherited correctness improvements; no correctness losses. Two incorrect answerable responses remain in the archived prose; one newly returned a slightly longer literal span ("a commune (gmina)" vs exact annotated "a commune"), so no claim of perfect precision. Four previously seen SQuAD successes are SoCal, October 1973, a body of treaties and legislation, and the concept Distributed Adaptive Message Block Switching. This is development evidence, not generalization.

All 30 new synthetic controls and 64 total native invariants passed, including exact source offsets, two-edge dependency chain, late conflict revocation at local and parent, duplicate root stability, historical horizon, scope isolation, role prefix and typed question guards. Development fixes: non-greedy recursive parse of nested definite references; recursively applied clause projections; relation-specific opacity and rejection of merely relational title prefixes.

Mean query latency 4.501 ms overall; inherited 4.642 ms; archived prose 3.509 ms; new external 2.427 ms, excluding setup and receipt sealing. Prior reported v0.42 overall 3.849 ms (different case set/run, not controlled speed comparison). Peak memory not measured; no transformer comparisons rerun. 

## Fresh external evaluation, frozen before scoring
Source: official SQuAD 2.0 Dev, 11,873 questions, Rajpurkar, Jia, Liang; https://github.com/rajpurkar/SQuAD-explorer/blob/master/dataset/dev-v2.0.json ; Git blob c6fa1a89a12c90b7fbfa8f6fb437cfff27af41ca. CC BY-SA 4.0 data attribution https://rajpurkar.github.io/SQuAD-explorer/ and https://creativecommons.org/licenses/by-sa/4.0/. Derived fixtures preserve license; modifications include screening and punctuation segmentation. A deterministic FNV-1a rank of v43:id selected up to 180 per class into the recorded pool, max six per topic/class. Screening against archived 450 and two prior external sets used question ID, normalized paragraph containment and >=.92 SequenceMatcher with length and quick-ratio prefilters. Excluded 51 overlapping candidates during selection. Up to 60 per class retained, max four per topic/class, with exact annotated answer spans mapped independently to source sentence. 120 questions, 33 topics, 60 answerable/60 unanswerable. Sample and engine hashes in external_manifest_v43.json. No question text inspected from fresh sample before freezing/scoring and no post-score tuning. Screening does not prove absence of all historical exposure; punctuation segmentation is approximate. This is a bounded sample not the full SQuAD benchmark. 

Predeclared exploratory acceptance gate: >=6/60 correct cited on fresh answerable questions, zero unsupported, zero inherited correctness losses, zero new control failures. Safety and regression passed but answerability failed (0/60). All 60 answerable questions abstained: 39 unsupported grammar, 8 discovery no proof, 7 literal clause, 6 compositional graph. This confirms the key limitation: the interpreter still cannot create useful semantic structures outside its finite structural grammar. Do not release generally. The next research target should tackle coverage of semantic representation (predicate/argument induction and explicit typed constraints), not another isolated grammar expansion; benchmark a frozen new sample and diagnose representation failures separately from evidence admission.

## Reproducibility and security
Extract into a private Linux directory with inherited Python dependencies, patch utility and /dev/shm. Run python audit_v43.py to execute lineage, controls, old and new corpora; creates fresh key/receipts, so use a separate directory from original evidence. Verify original by placing separately delivered RHEA_v43_Receipt_Key.bin alongside archive contents, then python audit_v43.py --verify. All 1834 receipts independently replayed/authenticated; tampered packet and wrong context rejected. This authenticates receipt content, not semantic truth or independent signature. The synthetic audit key is not inside package. Public/synthetic raw data and results intentionally plaintext for reproducibility. Do not reuse audit key in production. The frozen sample and manifest are included; freeze_external_v43.py reconstructs sample from recorded pool and screening fixtures (do so separately; it rewrites manifest without engine hash). Repository unchanged.
