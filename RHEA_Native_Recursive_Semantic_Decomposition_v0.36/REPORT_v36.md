# RHEA-QCI v0.36 — Native Recursive Semantic Decomposition
Research build, Zadien Labs — 2026-12-10

## Architecture
Preserves the exact v0.35 archive (SHA-256
d601cc38dce6069df31c4206818c820d77fc504d09367024f46e8c79f2ba7988)
and its nested lineage. The bounded decomposition module uses Python's
standard library; no external NLP model/parser, embeddings, or transformer.
The v0.35 symbolic graph is extended in a separate module. A parsed clause
may be recursively divided at explicit and/but boundaries and explicit
subject-relative "who" clauses. Shared grammatical subjects are propagated
only from identified positive active frames whose original clause begins
with that subject followed by a recognized verb; a passive semantic actor
is not promoted to grammatical subject. Each leaf must parse or the new
decomposition is rejected. Explicit after constructions are admitted only
for two positive, strictly chronological, single-year events. Before,
conditional, disjunctive and modal compound constructions are not newly
promoted to asserted facts. These are intentionally conservative policies;
not a full formal logic of natural language. A depth limit of 8, 32 leaves
and 128 recursive visits constrain each decomposition attempt; regex
runtime is not formally bounded. Each leaf carries its character range
within the stripped attribution body, and its inherited subject if any.
Original sentence indices remain the citation identifiers; the exact source
sentence is included in the inherited native PMR support digest. An inherited
subject is a reconstruction, not literal text in its leaf span. No
decomposition is attempted on a substituted cross-sentence pronoun.

Let D_s(c) be the set of parsed leaves for a clause c in scope s.
For a recognized conjunction c1 AND c2, D_s(c) is the union of
D_s(c1) and D_s(c2) only when both are nonempty and the operator and
subject binding are supported. Else no new proof is emitted. Composition
then uses the v0.35 typed atoms and exact entity joins. This structural
operation is not a new UCM equation. Native ReconciledPMR/RUM and
support-transition regulation remain unchanged as implemented in the
inherited gate. Categorical support is not calibrated truth probability.
The version is query-level integration, not a full distributed or
persistent lifecycle audit.

## Executed results
| Dataset | Cases | Correct decisions | Exact cited (answerable) | Unsupported (unanswerable) |
|---|---:|---:|---:|---:|
| Inherited controls | 853 | 853 | 467/467 | 0/386 |
| New decomposition controls | 26 | 26 | 13/13 | 0/13 |
| Newly authored prose | 20 | 16 | 7/11 | 0/9 |
| Archived prose | 450 | 227 | 2/225 | 0/225 |
| Total | 1349 | 1122 | 489/716 | 0/633 |

v0.35 was rerun on the new controls (13/26) and authored prose (9/20).
Inherited controls and archived prose remained unchanged from v0.35.
All 1349 receipt round trips and separate replay succeeded; two altered
or wrong-context packets rejected. Zero caught runtime failures.

Control fixtures deliberately target implemented operators. Some abstention
labels represent explicit conservative policy, not necessarily logically
unanswerable content (e.g. before or partially opaque conjunctions).
New prose was manually authored in this same development session, including
positive and negative examples outside the implemented grammar. It is not
an independently curated held-out corpus. Four answerable prose failures:
early nineteenth century (non-numeric date expression); drought causation
(causal decomposition); quantity in an occupy construction (predicate
coverage); several years later (relative temporal phrase). No gold-driven
changes were made after this prose run. The archived prose has previously
been inspected, and its unchanged severe coverage deficit prevents
a general release recommendation. Historical transformer/actor-check
benchmarks were not rerun.

Mean answer-path latency: inherited controls 4.706 ms; new controls
3.369 ms; authored prose 2.324 ms; archived prose 0.827 ms. Excludes
receipt writes and initialization; no GPU or AVX2 acceleration measured
for this sequential CPU control branch, no peak-memory comparison.
No speedup claim.

## Reproduction
Extract package; Python 3.10+ and inherited cryptography dependency.
Run python audit_v36.py to execute (overwrites generated results, receipts
and dedicated synthetic key). For archived receipt replay place separate
key RHEA_v36_Receipt_Key.bin beside the audit and run python audit_v36.py
--verify before rerunning. Baseline comparison is recorded separately
in baseline_v36.json, not authenticated by the per-case v0.36 receipts.
Encrypted receipts use inherited RHEA CryptoMethod, not a public signature.
Key excluded from ZIP. Raw synthetic fixtures and source are plaintext
for reproducibility. Package contains intact parent, implementation,
fixtures, results, encrypted receipts, and verification summary.

## Remaining boundaries
Unrestricted semantic decomposition is not established. The finite lexicon,
exact term matching, ambiguous references, conditional/causal semantics,
and relative time resolution remain limitations. The v0.35 gate can still
accept supported legacy patterns outside the extension; this is not a
global proof of correct abstention. Some rejected branches may be true
but not proved. The next target should be native temporal and causal
semantic differentiation with explicit temporal dependency graphs and
unknown-versus-contradictory proof states, before broadening the distributed
architecture. Work remains research-only.
