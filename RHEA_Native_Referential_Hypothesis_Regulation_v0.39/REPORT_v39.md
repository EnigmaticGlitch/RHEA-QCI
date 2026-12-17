# RHEA-QCI v0.39 — Native Referential Hypothesis Regulation
Zadien Labs | Research build | 2026-12-10

## Architecture
Intact v0.38 release embedded, SHA-256
b0230e65db370743a223146b282f164a34db5ce49903eeab127b65328069a606.
The new standard-library module maintains a scoped hypothesis ledger
for surname references anchored by explicit titled/person mentions,
descriptive designer roles, and explicit former names. No external
transformer, embedding model, learned parser, or LLM. The inherited
RHEA ReconciledPMR/RUM evidence gate and UCM mathematics are unchanged;
the new candidate logic is structural proof ingress, not a new UCM
equation. Prior explicit v0.38 aliases/revisions retain authority.
No deployed distributed or persistent lifecycle is exercised.

For reference r in scope s at evidence prefix t, H_s,t(r) is the
recognized candidate set. Each candidate has source anchors and a
status (admitted, excluded, pending, conflicting/invalid resolution).
A possible but untyped name can block premature resolution; only
supported candidates can be admitted. Explicit positive/negative
referential assertions constrain the set. Admission requires one
surviving supported candidate, not a highest score or answer
availability. Candidate generation is bounded, not an exhaustive
real-world identity universe; a unique recognized candidate is a
local contextual hypothesis, not proof of true identity.
Opaque capitalized name mentions with a known surname block rather
than establish identity. Competing values or explicit negation veto
proof. Scoped former-name declarations establish identity equivalence,
not the date or duration a label was valid. Qualified designer role
uses the explicitly named object. No general role or pronoun inference.

Each evidence prefix recomputes candidate status and supplies
supported answer roots to the inherited native gate. The sequence
0->1->0->1 demonstrates admission, revocation and later reconciliation
only upon evidence changes. Historical queries replay evidence prefixes,
not persistent physical clock states. No weighted confidence,
probability calibration, or new hysteresis time constant is claimed.
An inherited parsing failure exposed by new prose caused a
cross-sentence clause fragment to appear as a noun-phrase answer.
A surface-span integrity guard now blocks such who/what answers
while exempting common honorifics and initials; this is a bounded
guard, not general sentence segmentation.

## Executed results
| Dataset | Cases | Correct decisions | Exact cited answers | Unsupported answers |
|---|---:|---:|---:|---:|
| Inherited controlled | 974 | 974 | 520/520 | 0/454 |
| New hypothesis controls | 36 | 36 | 14/14 | 0/22 |
| Earlier authored prose | 20 | 20 | 11/11 | 0/9 |
| v0.38 identity prose | 20 | 17 | 9/12 | 0/8 |
| New authored hypothesis prose | 16 | 14 | 5/7 | 0/9 |
| Archived prose | 450 | 227 | 2/225 | 0/225 |
| Total | 1516 | 1288 | 561/789 | 0/727 |

v0.38 rerun on new controls: 21/36 vs 36/36; new authored prose
8/16 vs 14/16. Prior identity prose improved 14/20 to 17/20
(implicit surname, descriptive designer and former name).
New prose initially 13/16 with one unsupported cross-sentence answer.
The span guard fixed that observed defect; final 14/16, 0 unsupported.
Remaining new positive failures: untitled surname in fused multi-sentence
text and decade-relative descriptive reference. Three prior identity
prose failures remain (unstructured corrections, multiple sentences
in one source, predecessor relations). No changes made to recover these
remaining failures. Datasets authored in development session, not
independently curated held-out data. Controlled negative cases sometimes
encode policy abstention, not objectively unanswerable questions.
Archived broad prose coverage remains extremely low; no general release
or superiority claim.

12 inherited identity invariants and 12 new hypothesis invariants pass:
late candidate revocation, historical snapshot, explicit reconciliation,
retention of both candidate identities, provenance, same-value ambiguity,
no selection by answer availability, duplicate evidence does not increase
root count, scope isolation, qualified role, cross-sentence span guard
and explicit negative constraint provenance. Example: Rossi retired
1981 becomes unresolved on introduction of a second Rossi; the
explicit differentiation reinstates 1981. Trace root counts [0,1,0,1].
All 24 checks also run after authenticated receipt replay.

Mean answer-path latency: inherited controls 5.571 ms; new controls
3.824 ms; earlier authored prose 2.998 ms; identity prose 4.130 ms;
new authored prose 3.209 ms; archived prose 0.909 ms. Excludes receipt
writes and initialization. Sequential CPU control branch, no CUDA,
Torch or AVX2-specific kernel or peak memory measurement. No speedup
claim. Zero caught runtime failures.

## Reproduction and security
Extract package; Python 3.10+ and inherited cryptography dependency.
Run python audit_v39.py to reproduce (regenerates results, receipts
and synthetic key). For archived receipt replay BEFORE regenerating,
place separately provided RHEA_v39_Receipt_Key.bin beside the audit
and run python audit_v39.py --verify. 1,516 authenticated round trips and
separate replays; tampered and wrong-context packets rejected (2/2).
Key excluded from ZIP. Baseline comparison separately stored, not
sealed within v0.39 evaluation receipts. Raw synthetic materials and
source plaintext for reproducibility, not confidential payloads.
No public signature or crypto certification claim.

## Limitations / next target
Recognized names/roles are heuristic and finite; opaque mention detection
may miss names or falsely block a valid reference. A unique candidate in
recognized context is not globally unique. Former-name relation does not
encode label validity dates. Explicit v0.38 correction mechanism retained,
not extended to arbitrary prose revisions. No independent corpus,
full lifecycle, memory scalability or general inference proof. The
next target is native contextual segmentation and candidate proof
coverage: sentence/clause boundaries and relative descriptive anchors,
followed by blind independently authored evaluation. Keep research-only.
