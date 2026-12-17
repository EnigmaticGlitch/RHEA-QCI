# RHEA-QCI v0.35 — Native Compositional Semantic Representation
Research build | Zadien Labs | 2026-12-10

## Method and architecture
The intact v0.34 release is embedded with its predecessor chain. Its SHA-256 is
`30f01a28bbb724feeb03c8c4f79a8d88d8c0abe12eea4bc1842109ec93ab197c`.
This is a bounded symbolic extension, not a new learned model or a claim of
general semantic comprehension. The standard-library grammar transforms
explicit clauses into immutable typed atoms (scope, actor, relation, patient,
surface values, time, place, polarity, modality, supporting sentence indices).
A finite authored lexicon normalizes selected predicate variants; no external
parser, transformer, embeddings, or LLM is involved.

For scoped atoms A=(s,a,r,b,t,l,p,m,C), composition uses exact normalized
entity identity within a single scope. For example, found(a,b) and
located(b,l) yield location l of the entity founded by a, provided the
referent is unique and the matched evidence is positive and noncontradictory.
Provenance is the union of the two support sets, with the projected fact's
sentence as primary citation and the intermediate relation as an anchor.
Negative matches, ambiguous references, related unparsed assertions (within
the implemented detection rules), and unresolved candidate disagreement
can veto proof. A year interval is not silently reduced to its endpoint
when a unique year is asked. Agentless passive assertions do not invent agents.
Modal clauses are excluded from asserted facts, not fully modeled as modal
worlds. Pronoun binding is allowed only in a restricted preceding-event
pattern with one entity.

The native v0.34 gate remains the authority for prior explicit corrections,
status records and its OPEC theme bridge. Compositional proof ingress calls
the existing v0.26 ReconciledPMR/RUM sequence through the v0.34 gate, including
parent propagation and root digest binding supporting sentences/anchors.
Native equations are unchanged; the diagnostic root value 1 and sigma .05
are not calibrated probabilities of truth. This is query-time integration,
not an end-to-end exercise of the v0.33 persistent lifecycle or distributed
authority. The proof is support-relative, not independent truth verification.

## Executed results
| Evaluation | Cases | Correct decisions | Exact cited answers | Unsupported answers |
|---|---:|---:|---:|---:|
| v0.34 controlled regression | 629 | 629 | 347/347 | 0/282 |
| New compositional controls | 224 | 224 | 120/120 | 0/104 |
| Archived prose | 450 | 227 | 2/225 | 0/225 |
| Total | 1303 | 1080 | 469/692 | 0/611 |

Initial 144-case compositional prototype and the intermediate 192-case run
both passed the 629 prior cases and all new controls, but yielded 0/225
exact cited prose answers. The final grammar was extended after observing
question and sentence forms in the archived corpus. Consequently the final
prose result is exploratory, not independently held out. The two exact
answers are 1953 for REM sleep discovery (citation 6, zero-based), and six
for the number of Main Quadrangles quadrangles (citation 1). An additional
answer returned "three" with citation 1 where gold was "three museums."
It failed exact matching and is not counted as correct. The remaining
222 answerable prose questions received no answer. All 225 unanswerable
prose questions received no answer. The historical lightweight actor
check reported 161/225 exact cited and 122/225 unsupported; its performance
was not re-executed by this audit. These results are not a speed or general
accuracy improvement over that earlier verifier.

New cases consist of eight synthetic entity/date bundles across 28
rule families: active/passive paraphrase, object and actor roles, role swap,
apposition, relative clauses, joins, wrong actor/missing/contradictory joins,
bounded and ambiguous pronouns, modality, negation, complementary evidence,
nested scope and leakage, fronted dates, agentless passives, nonunique year,
first event vs lack of first-event assertion, quantities, wrong unit,
contradictory quantity, relative quantity, date with coordinated passive
agents, and no invented agent. These design-controlled templates measure
regression behavior, not independent language generalization.

Examples (zero-based sentence indices): "Where is the Museum that Mara Venn
founded?" -> Orin City, primary citation 1, anchor 0. "When did Lumen Museum
close?" -> 1997, primary citation 1, anchor 0. Original OPEC question
"When did commodities readjust to oil prices?" -> abstain; supported paired
question about return to Bretton Woods levels -> 1973–1974, citation 5, anchor 2.

Mean measured answer-path latency: legacy controls 6.924 ms; new controls
4.091 ms; archived prose 0.780 ms. Timing excludes receipt writes and harness
reconstruction. Timing is not comparable to earlier end-to-end benchmarks.
CPU sequential symbolic branch; no CUDA, Torch or AVX2-specific kernel was
needed or measured; no peak-memory measurement. No transformer rerun.

## Audit and reproduction
Run Python 3.10+ in extracted package; inherited RHEA crypto requires the
cryptography package. Run `python audit_v35.py` to execute the audit
(regenerates results, encrypted receipts and a fresh synthetic audit key).
For archived receipt replay, place the separately delivered key in the same
directory and run `python audit_v35.py --verify` BEFORE regenerating.
All 1,303 final records authenticated and matched canonical raw results
in a separate invocation; tampered ciphertext and wrong context rejected.
The key is excluded from the package. Receipts exercise inherited RHEA
CryptoMethod authenticated encryption; they are not an independent public
signature. The plaintext synthetic benchmark code and raw results are
provided for reproducibility, not confidential payloads.

## Limitations / release decision
Keep in research build. The major unresolved boundary is semantic coverage:
finite grammar, limited entity and reference resolution, modality exclusion,
no general coordination/quantification or unrestricted clause decomposition,
and incomplete detection of conflicting unparsed evidence. Prompt source
identifiers are strings, not authenticated external authorities. No new
production integration, independent held-out corpus, full distributed
lifecycle test, memory benchmark, or general novelty proof is claimed.
Next target: native clause-level decomposition and independently authored
prose testing while preserving scope, source authority and recursive memory.
