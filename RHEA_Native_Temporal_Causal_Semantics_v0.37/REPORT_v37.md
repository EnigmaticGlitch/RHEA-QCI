# RHEA-QCI v0.37 — Native Temporal and Causal Semantic Differentiation
Zadien Labs | Research build | 2026-12-10

## Architecture and lineage
The intact v0.36 ZIP is embedded (SHA-256
0b62f04ad0b0d386ceb08b5b91b2fa2814adb46f99fe52efa59b84f59f31c532).
The v0.12 Runtime Relativity domain audit is retained as a reference
archive. Its README describes separate domain checks, not a physical
relativity or inference-scheduler experiment; it is not rerun here.
The inherited v0.30 temporal-authority module distinguishes event_time,
valid_from and received order. v0.37 uses the existing v0.36 scoped
semantic graph as fallback and invokes the existing native ReconciledPMR
gate for newly supported proofs. It does not alter UCM equations or
integrate/retest the full persistent distributed temporal lifecycle.

The new standard-library module defines scoped event frames (actor,
predicate, patient, surface temporal expression, time kind, exact year
if available, offset, citation, preceding event digest, and original
clause). Source sentence indices and clause identities are distinct.
For an explicitly identified predecessor E1 with year y1 and an explicit
integer offset d, y2=y1+d (earlier => negative d). Recursive dependencies
preserve all supporting source indices; an antecedent must be in the
same selected scope and immediately preceding clause/sentence. A vague
offset or century phrase never becomes a fabricated exact year.
Contradictory or related unparsed evidence can veto a proof, including
within the same sentence. Conflicting anchor dates veto derived answers.
A limited nominalization pattern supports an explicit construction event
and a unique head-noun mention; a competing head mention prevents selection.
This is not unrestricted temporal reasoning or physical relativity.

Causation is a separate typed operation: explicit forced/caused/prompted
and bounded because clauses can provide a textual cause for a specific
actor/action/patient effect. Mere chronology does not imply cause; no
transitive causal inference or independent causal truth verification is
claimed. Modal, conditional, negative or competing relevant clauses are
conservatively excluded or vetoed. Quantification admits the explicit
number, unit and location in a bounded occupy pattern. Contradictions and
unknown precision receive distinct proof status when new proof path is used.
Existing native gate uses diagnostic support value/sigma, not calibrated
truth confidence. No external parser, transformer, embeddings or trained
model. Sequential CPU control branch, no CUDA/AVX2-specific kernel measured.

## Executed benchmark
| Dataset | Cases | Correct decisions | Exact cited answers | Unsupported answers |
|---|---:|---:|---:|---:|
| Inherited controlled | 879 | 879 | 480/480 | 0/399 |
| New temporal/causal controls | 49 | 49 | 17/17 | 0/32 |
| v0.36 authored prose | 20 | 20 | 11/11 | 0/9 |
| Archived prose | 450 | 227 | 2/225 | 0/225 |
| Total | 1398 | 1175 | 510/733 | 0/665 |

v0.36 direct baseline on new diagnostics: 32/49 (v0.37 49/49).
v0.36 authored prose: 16/20 (v0.37 20/20). The four prior failures
explicitly motivated development: early nineteenth century, several years
later, A series of droughts, Two. Exact answers/citations all recovered.
These are known diagnostic cases, not independently held-out improvements.
New controlled cases include scope isolation, ambiguous anchors,
contradictory and negated anchor clauses both across and within sentences,
relative chain, vague precision, actor and patient swaps, causal
negation, modal and conditional causes, absence of causal link,
multiple causes, quantity unit and location mismatch, and temporal
recording versus occurrence. Some negative labels represent conservative
abstention policy, not proof that content is objectively unanswerable.
One controlled chain yields 1985 from 1980 + 3 + 2, with citation 2 and
anchors [0,1] (zero-based). No historical transformer benchmark rerun.
Archived prose remained at two exact cited answers and zero unsupported;
coverage is inadequate for general release.

Mean answer-path latency (excludes receipt writes and initialization):
inherited controls 4.004 ms; new controls 2.373 ms; authored prose
3.257 ms; archived prose 0.752 ms. No comparative speedup claim, no memory
measurement, no GPU benchmark. Zero caught runtime failures.

## Receipt verification and reproduction
1,398 authenticated receipt round trips, 1,398 separate matching replays,
two altered/scope-mismatched ciphertext rejection tests passed.
Baseline comparison separately recorded, not part of v0.37 receipts.
Python 3.10+, inherited cryptography dependency. Extract and run
python audit_v37.py. To replay archived receipts BEFORE regenerating,
place the separate synthetic key alongside audit and run
python audit_v37.py --verify. Key intentionally excluded from ZIP.
No public signature or production crypto security claim. Raw synthetic
benchmark materials in plaintext for reproducibility. Temporary extracted
native modules cleaned by TemporaryDirectory.

## Limitations and next target
Finite lexical templates and local adjacency; no calendar date algebra
beyond year offsets, arbitrary temporal graph, probabilistic uncertainty
or open-world causality. Causal multiple evidence conservatively abstains
rather than claiming causes are mutually exclusive. Native source authority
not authenticated at semantic text level. Related assertion detection is
lexical and incomplete. Article normalization and restricted head-noun
matching are heuristic, not full entity resolution. Textual cause does
not prove counterfactual causality. Full v0.30 temporal federation and
runtime-relativity metrics remain outside this benchmark.
Major unresolved issue is broad prose coverage despite targeted improvements.
Next target: native semantic event identity and referential continuity,
with independently authored prose and adversarial coreference tests.
Keep research-only.
