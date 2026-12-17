# RHEA-QCI v0.41 — Native Semantic Dependency Coverage
Zadien Labs | Research build | 2026-12-10

## Executive conclusion
Bounded graph inference succeeds the controlled acceptance tests;
generalization acceptance fails. Do not release as general semantic
intelligence. The external fixture remains frozen; do not tune on it
and subsequently describe it as held out.

## Architecture
Intact v0.40 parent embedded, SHA-256
40bd5f665248190d6bc970245d57d265bb401717d80444cc20f4f56184b12d5e.
The new standard-library native graph supplement extracts explicit
typed and polarized edges from v0.40 immutable source spans and v0.36
symbolic atoms. Edges hold subject, relation, object, surface, polarity
and supporting segment indices. Graph selection is scoped; a bounded
location path (8 edges) constructs nested spatial dependencies.
Typed endpoint must be explicitly supported. A query selecting an
entity by actor/action plus type requires exactly one admissible entity
before traversal, regardless of answer availability. Geography-typed
containment can be inverted; negative containment generates a negative
inverse, administrative base is not spatial containment, and explicit
nonspatial intermediate types are rejected. Untyped intermediate nodes
still require an explicit location edge; this is a restricted textual
assumption. Membership is direct, explicitly nontransitive.
Unknown, modal or conflicting recognized relevant evidence can block
the graph proof. Duplicate edges retain earliest proof; ambiguous
routes, cycles, missing types and role swaps abstain.

For directed path P=(e1,...,ek), each edge's admissibility is required;
the proof support is union of its source spans. Endpoint identity and
type constraints are separately enforced. Every original source prefix
is reconstructed and passed through inherited native ReconciledPMR/RUM
gate; late competing evidence revokes roots, while historical prefix
queries retain earlier support. The gate digests actual original
sentences, anchors, edge path and exact source spans. Existing UCM
equations unchanged; this is new structural proof ingress rather than
a new UCM equation. No LLM, embeddings, external parser or transformer.
Full persistent distributed lifecycle not exercised.

## Executed benchmark
| Dataset | Cases | Correct decisions | Exact cited answers | Unsupported answers |
|---|---:|---:|---:|---:|
| Inherited controlled | 1057 | 1057 | 558/558 | 0/499 |
| New dependency controls | 37 | 37 | 14/14 | 0/23 |
| Earlier authored prose | 20 | 20 | 11/11 | 0/9 |
| Identity prose | 20 | 19 | 11/12 | 0/8 |
| Hypothesis prose | 16 | 15 | 6/7 | 0/9 |
| Segmentation prose | 16 | 14 | 9/11 | 0/5 |
| Archived prose | 450 | 227 | 2/225 | 0/225 |
| External frozen prose | 12 | 5 | 0/7 | 0/5 |
| Total | 1628 | 1394 | 611/845 | 0/783 |

v0.40 rerun: 23/37 new controls versus v0.41 37/37. No controlled
regression; authored prose and archived metrics unchanged. All
36 inherited invariants and 12 new dependency invariants pass.
New assertions test exact source offsets, all path dependencies,
late revocation, historical view, no duplicate support root,
identity-before-selection, scope, type conflict, cycle,
nontransitive membership, negative inverse and same-record spans.
One harness assertion initially used mixed-case expected native
value; corrected it to the normalized value 'neris' without changing
the engine. All invariants verified again on authenticated rows.

## Independent external evaluation
Source: https://raw.githubusercontent.com/huggingface/transformers/main/tests/fixtures/tests_samples/SQUAD/sample.json
Retrieved via GitHub public fetch. It is an independently authored
SQuAD fixture, not authored for RHEA. The 14 questions covered four
passages, 8 answerable and 6 unanswerable. No question IDs overlapped
the archived corpus; normalized paragraph equality/containment or
SequenceMatcher >=0.92 detected two questions from an overlapping
passage. Excluded both before evaluation. Retained 12 questions,
7 answerable and 5 unanswerable, across three passages; overlap
screen cannot rule out all prior exposure. One example previewed
during acquisition; not fully blind. Frozen raw fixture stored in
compact JSON form, SHA-256:
cfcf6098b876d45c14c377ef39adf52e254fc2eb12df84e3f60dd1a6c5de5aeb.
Prepared case file SHA-256:
b1f95aa23d9288a2dff65d040de97bd1881aac65682a92b2926b8bf6ecba3bfa.
Gold protocol maps independently defined punctuation sentence
boundaries to each annotated character span; accepts any supplied
answer string with its mapped supporting sentence. Source and
selection manifest included. No rule tuned against evaluation outcomes.
v0.40 and v0.41 both scored 0/7 exact cited and 0/5 unsupported.
Distinct external passages/question authorship provide a small
independent generalization check, not statistically robust evidence.
The archive remains previously inspected. Both sets show severe
coverage deficits. Zero unsupported answers largely reflects
abstention; it is not proof of factual correctness or broad safety.

## Timing and security
Mean answer-path latency: inherited controls 4.256 ms; new graph
controls 3.544 ms; external frozen 0.661 ms; archived 1.248 ms.
Excludes initialization and receipt writes. CPU sequential graph
control branch, no CUDA/Torch/AVX2-specific kernel or peak memory
measurement. No comparative speedup claim. Zero caught runtime failures.
1,628 authenticated round trips and separate replays; two tampered/
wrong-context checks rejected. Baseline comparisons recorded separately,
not sealed as v0.41 receipt rows. Key excluded from ZIP; raw source,
synthetic fixtures and results plaintext for reproducibility. No public
signature or production crypto certification. Temporary extraction cleaned.

## Reproduction
Extract package, Python 3.10+ and inherited cryptography dependency.
python audit_v41.py executes all cases and regenerates results,
receipts and a synthetic key. For archived replay BEFORE regenerating,
place separately delivered RHEA_v41_Receipt_Key.bin beside audit and
run python audit_v41.py --verify. Frozen case and fixture checksums
are validated by the audit; separate replay verifies the recorded
canonical evaluation rows and all 48 invariants.

## Next research direction
Graph proof regulation has progressed, but relation discovery has not
generalized. The remaining bottleneck is broad native extraction:
clause and phrase spans, event roles in unfamiliar syntax, compositional
question planning, evidence candidate generation and contradiction
handling. Need a frozen larger independently curated benchmark with
development/test separation and coverage as a release criterion.
The small external fixture is now observed and must not be reused
as genuinely blind test data. Keep v0.41 research-only.
