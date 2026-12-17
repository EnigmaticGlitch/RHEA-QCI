# RHEA-QCI v0.40 — Native Contextual Segmentation and Semantic Reconstruction
Zadien Labs | Research build | 2026-12-10

## Architecture
Intact v0.39 parent embedded; SHA-256
84942fb1ef92791cdb31ba83887c4031669277027a09c7bd76eb1c551d4587bf.
Native Python standard-library structural supplement; inherited
ReconciledPMR/RUM gate and UCM equations unchanged. No external NLP,
transformer, embedding or learned model. The inherited cryptography
dependency remains used for authenticated receipts.

Each source record S_i remains immutable. A bounded segmentation span
is (i,start,end,scope,text), with text=S_i[start:end]. Punctuation
boundary recognition excludes common honorifics, initials and ellipses;
decimal periods do not meet the whitespace trigger. Only fully
recognized attribution bodies are split; opaque quotation structures are
not promoted. Scoped views reconstruct the attribution envelope for the
inherited semantic parser, but the final native gate binds original source
sentences and anchor indices plus a digest of exact support spans and
bounded reconstruction records. No rewritten source is treated as the
original evidence. Historical queries use original source-record prefixes;
an input record may contain multiple logical sentences. The new path
is bounded to 128 segments, inherited bounds remain. Prefix reconstruction
is not persistent distributed lifecycle execution.

The bounded explicit relative reconstruction supports (1) same-actor
decade offsets, (2) predecessor demolition relative to explicitly dated
rebuilding, and (3) former/latter references after explicit two-item
introductions. Missing, conflicting or ambiguous dependencies abstain.
Former/latter outputs the explicitly stated role/entity surface, not
an invented personal name. An unsupported relative description cannot
stand in for an identified answer. Natural-language correction grammar
accepts "The <event> year of <entity> was corrected from YYYY to YYYY"
for an identified event frame with uniquely matching entity/relation.
Actor-ambiguous events, missing old evidence, mismatched prior year,
forks and competing unmarked dates fail closed. Duplicate revision
retransmission does not add a native root. Correction assertions are
unverified textual evidence, not external authentication.

## Executed results
| Dataset | Cases | Correct decisions | Exact cited answers | Unsupported answers |
|---|---:|---:|---:|---:|
| Inherited controlled | 1010 | 1010 | 534/534 | 0/476 |
| New segmentation controls | 47 | 47 | 24/24 | 0/23 |
| Earlier authored prose | 20 | 20 | 11/11 | 0/9 |
| Identity prose | 20 | 19 | 11/12 | 0/8 |
| Hypothesis prose | 16 | 15 | 6/7 | 0/9 |
| New authored segmentation prose | 16 | 14 | 9/11 | 0/5 |
| Archived prose | 450 | 227 | 2/225 | 0/225 |
| Total | 1579 | 1352 | 597/824 | 0/755 |

Direct v0.39 baseline rerun: 22/47 new controls and 5/16 new prose;
v0.40 47/47 and 14/16. Old identity prose recovered two cases
(multi-sentence input and predecessor reconstruction); hypothesis
prose recovered one (decade-relative date). The remaining old
identity case lacks a named/identified building for a correction;
remaining old hypothesis case involves untitled surname in compound
prose. New authored prose initially 13/16 (one incorrect descriptive
answer "The former"). Added bounded explicit ordered-reference
resolution with controls; final 14/16. Two positive failures remain:
unstructured revised completion date and implicit causal explanation.
These are controlled and same-session authored diagnostics, not
independently curated held-out results. Some negative labels represent
conservative abstention policy. Archived prose remains 2/225 exact
cited despite zero unsupported answers; broad coverage insufficient.

12 new source/reconstruction invariants and 24 previous invariants
pass, including exact offsets, honorific preservation, nested scope,
same-record two-span support, cross-record anchor, correction
1902->1904->1905, fork revocation, historical source-prefix preservation,
duplicate no-root-change, ordered reference provenance and ambiguous
event correction rejection. An initial invariant assertion compared
a pre-JSON tuple to a list; fixed the check to compare tuple contents
both before serialization and during replay. No semantic result was
changed by that harness fix. All checks rerun after receipt authentication.

Mean answer-path latency: inherited controls 4.708 ms; new controls
6.328 ms; new prose 4.731 ms; identity prose 4.461 ms;
hypothesis prose 4.086 ms; earlier prose 3.381 ms; archived prose
1.085 ms. Excludes initialization and receipt writes. Sequential CPU
control branch; no CUDA/Torch/AVX2-specific kernel or peak memory test.
No speedup or production scalability claim. Zero caught runtime failures.

## Reproduction and security
Extract ZIP; Python 3.10+ plus inherited cryptography dependency.
Run python audit_v40.py to execute (regenerates raw results, receipts,
and synthetic key). To replay archived receipts BEFORE regeneration,
place separately delivered RHEA_v40_Receipt_Key.bin beside audit and
run python audit_v40.py --verify. All 1,579 round trips and replays
authenticated; tampered/wrong-context packets rejected 2/2.
Key excluded from ZIP. Baseline comparison recorded separately,
not sealed within v0.40 receipts. Raw synthetic data and source
plaintext for reproduction. No public signature or production crypto
certification. Temporary native extraction cleaned automatically.

## Remaining boundaries
Heuristic segmentation, limited attribution grammar, finite semantic
patterns, local relative anchors, explicit correction syntax and
lexical conflict detection. The prototype does not establish general
hierarchical discourse understanding, implicit causal proof, source
authentication, or persistent distributed lifecycle. Independent
blind prose is not available in this run; archived 450-question
evaluation is previously inspected. Research only.
Next target: native semantic dependency coverage and constraint-driven
reconstruction across unstructured prose, with frozen independent
evaluation as the principal acceptance criterion.
