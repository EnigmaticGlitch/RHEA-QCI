# RHEA-QCI v0.46 | Native Semantic Hypothesis Investigation
Zadien Labs research build • 12 December 2026

## Decision

Keep this version in research. The audit reproduced the 120 earlier pool digests and ranks. Of the 50 previously recalled but unanswered items, 29 had no v0.45 question plan. The remaining 21 had plans but zero recorded structural matches. None provided a verified candidate for the v0.45 cloze path to send to PMR. The earlier diagnostic enumerated spans independently of the production path. A label in that pool does not mean PMR rejected a valid proof. The next intervention should target the translation from ordinary questions to verifiable claims.

The new path recognized two of those 50 questions. It verified 1977 in the sentence about the merger of Harvard and Radcliffe admissions (source index 2, offsets [60,64)). It withheld a count when the source said many species and the question asked about most species. The new verifier has no rule equating these quantifiers. The other 48 were outside the new plans. These are development observations. The review CSV includes all 50 IDs, source records, matching spans, ranks, stage counts, and editorial observations. Its suggested semantic obstacles are manual interpretations, separate from the measured checks. They are never supplied to the engine.

## Implementation

The archived v0.45 build is embedded unchanged, with its hash checked on extraction. The audit reconstructs the inherited RHEA interpreter and refits the hash-checked v0.44 rulebook. The v0.45 path retains authority except for two narrow corrections. A dated passive agent may be shortened to a verified name at the same citation. An explicit alternative account may revoke a previously accepted quantity. Both issues surfaced in new development controls.

New bounded plans cover event nominalizations, passive agents, counts and units, explicit causes and two-step object-to-location questions. The latter recursively establishes an object, verifies its requested type, then resolves its location. Every successful edge needs an exact scoped literal span in the retained proposal pool, unique case-folded value, and no related veto. For prefix h, the evidence set is the matching source-bound proofs at or before h. Each edge requires one distinct value and an empty veto list. Proof identity binds the scope, question, terminal evidence and intermediate dependencies. Prefixes are reconciled through the inherited semantic_context.gate and ReconciledPMR. Dependency forks and late conflicts can revoke local and parent support. Historical views stop at the specified source horizon. The UCM recurrence and gating thresholds are unchanged. Recursive investigation is limited to one intermediate node. This is a finite symbolic extension. No external language model or parser was used.

The diagnostic path independently regenerates the final scoped pool and checks v0.45 cloze plans and new v0.46 plans. In the ledger, old_matches records source-bound structural matches, correct_structural scores either diagnostic proof against the exact annotated answer and source, and pmr_attempt counts whether a new investigation proof actually entered a query timeline. Older successful pathways can bypass both diagnostics. The fields therefore describe overlapping stages, not a single sequential denominator. The digest checks and the post-run review use annotations only for evaluation. No ranked candidate by itself grants a decision.

## Executed benchmark

| Set | v0.45 | v0.46 |
|---|---:|---:|
| New synthetic controls, correct | 21/34 | 34/34 |
| Inherited cases, correct | 1756/2169 | 1757/2169 |
| Prior 60 answerable, exact cited | 1 | 2 |
| Fresh 60 answerable, exact cited | 1 | 1 |
| Fresh 60 unanswerable, answers emitted | 0 | 0 |

Fresh pool recall was 53/60 (88.3%) at 2048 and 29/60 at 32. Of 60 answerable items, 37 had a v0.45 plan, one had a new investigation plan, one had an exact structural proof across either diagnostic, and zero went through the new investigation PMR path. The sole correct final answer came from v0.45. The fresh target of six exact cited answers failed. Candidate recall exceeded the 80% threshold. There were zero inherited correctness losses, zero control failures and zero observed unsupported answers. There is no demonstrated improvement in fresh answerability. Candidate enumeration covers many literal spans by construction.

Across 2,323 cases, 1,852 were correct including 704/1,175 answerable and all 1,148 unanswerable. Two incorrect answerable responses remain. The original OPEC pair and all 192 role-swap questions remained correct. All 98 checks passed, including 11 new checks. The benchmark contains synthetic controls and repeated development data. Aggregate correctness has limited external validity. Mean query time was 6.927 ms overall and 9.122 ms on fresh prose, excluding standalone diagnostics, training, archive initialization and receipt encryption. Symbolic code ran on CPU. No CUDA device was available. Peak memory and a matched performance comparison were not measured.

## Data and reproducibility

The fresh set uses the unused portion of the v0.45 SQuAD 2.0 Dev pool in reverse order. It excludes v0.44 training topics and checks previous training and evaluation IDs and normalized passages for equality, containment and high similarity (SequenceMatcher >=0.92 after length and quick-ratio filters). The selection skipped 212 overlapping candidates and retained 60 per class across 15 topics. Previous topics may recur. It is a new sample from the same public corpus, not independent corpus validation. Punctuation splitting may produce incomplete records. The engine and cases were hash-locked before fresh evaluation. No post-score changes to the semantic engine. The review-only command was added afterward.

Data attribution: Rajpurkar, Jia and Liang, SQuAD 2.0, https://rajpurkar.github.io/SQuAD-explorer/ . Git blob c6fa1a89a12c90b7fbfa8f6fb437cfff27af41ca in https://github.com/rajpurkar/SQuAD-explorer/blob/master/dataset/dev-v2.0.json . Derived data under CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/ . Changes include selection, segmentation, annotations and diagnostic review.

Use Linux with Python 3.12, cryptography, patch and /dev/shm. Extract the kit into a private directory and place the separately supplied audit key beside the script. Run python audit_v46.py --verify to authenticate 2,323 ordered query packets, 240 diagnostic packets and the sealed model, reject tampering and a wrong context, and rerun invariants. Run python audit_v46.py --review to regenerate the CSV from recorded ranks and source spans. Run python audit_v46.py in a separate copy for a full refit and new evaluation because it replaces generated evidence and the audit key. The optional freeze_v46.py reconstructs the sample from supplied inputs and rewrites its manifest without the engine lock. Use a disposable copy for that operation. The kit includes plaintext research fixtures, results and review for reproducibility. The review CSV is derived separately and is outside the encrypted receipt set. Authentication establishes integrity under the audit key. No production security or general semantic reliability claim is implied.
