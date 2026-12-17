# RHEA-QCI v0.63 technical report
## Native Recursive Claim-Local Authority and Semantic Dependency Formation

Zadien Labs | Paul M. Roe research program | December 13, 2026

**Disposition: retain v0.63 as the preferred bounded decision-integrity research candidate; not a general natural-language release or LLM replacement.** Preserve v0.61 and v0.62 as immutable comparators. No upstream repository change.

### 1. Research question

The v0.62 experiment used 22 authenticated multi-role layouts induced from 66 annotated constructed pairs with 111 negative contrasts. It rejected one previously correct Cedar Hall answer because a correction for Maple Hall mentioned the same year. It also failed to revoke an inherited answer after a passage-wide withdrawal. This work separates claim identity, semantic dependencies, date coincidence, and authority state. The original PMR admission and canonical math are unchanged. The working runtime is reconstructed from the inherited archives; it calls no external parser, pretrained model, transformer, embedding service, or LLM. The research implementation and annotations were assistant-engineered: this is not evidence of autonomous natural-language discovery.

### 2. Implementation and alternatives

- **v0.61:** frozen prior selected comparison; v0.62 is recovered and reexecuted, including the overbroad reviewer.
- **Claim-local:** complete previously admitted typed source/layout bindings, role identity, query precision, explicit correction ownership and bounded contextual review. Same date alone is insufficient identity. A named correction about another explicitly identified event or predicate can be complementary; one explicitly fictional correction envelope does not change an independently supported actual claim. Unknown related/deictic evidence remains unresolved.
- **Claim-local + dependency (selected):** adds bounded independent-clause segmentation and explicit ordered replacement chains. The only permitted split delimiters are semicolons and comma-plus-explicit conjunctions, with quote, conditional, reported/nonassertive and unresolved-sibling safeguards. The entire original source remains bound to the proof. No arbitrary substring fallback.
- For precise day queries, a bare year or month/year is not enough. This is a deliberate semantic precision decision, not support for inferred dates.
- The rule grammar, identity/morphology heuristics, correction envelopes and splitter are human/assistant-authored operators. The v0.62 model is loaded and authenticated unchanged (ID below), not refit. The v0.63 tests are a bounded intervention, not new general semantic induction.

A claim record carries source index, exact character span, original role spans, query roles, scope, model/rule IDs, source hash, date projection, and dependencies. A semantic edge links the affected claim and original source: distinct-typed-proposition, different explicit owner or predicate, separate explicit clause, unknown anaphora, unbound revocation, global withdrawal, replaces, etc. An edge is a semantic compiler decision; it is not an independent native observation root. Unresolved relevance and competing full proposition identities cause abstention. Nonassertive/ambiguous clauses do not earn authority from lexical overlap.

### 3. Native recursive reconciliation

Let C be the full event proposition with role and scope identity; let r_i be a source record and t_i its exact temporal witness. Each revision must be an exact complete record containing an old/new substitution; a named revision additionally binds the sole entity role and a compatible predicate nominal. Bound: original plus at most seven chronological replacements, with no repeated date, no competing source or unparsed record, no out-of-scope or noncontiguous correction. A bare directive cannot reopen an inherited rejected answer without prior affirmative output. The source/query relation must first be independently reconstructed using the authenticated typed layouts.

For a chain, the compiler forms native timeline [[p0], [p1], ..., [pk]] with p_i containing the exact dated value, exact citation, all preceding source indices as anchors, and a proof key committing to full event representation and ordered lineage. The original semantic_context.gate performs actual local and parent ReconciledPMR support transitions, archives changed roots, and releases reconciliation holds using inherited logic. It emits only the final value if local trust >= 0.50, PMR is open and state fresh, with nonempty equal local and parent root sets. Intermediate dates remain internal.

Canonical inherited math: the original grammar and native_pmr execute Psi (0.85 scaled observation + 0.15 previous Psi), Delta (absolute first difference on this path), Phi equilibrium, immutable-evidence Bayesian precision update, trust dynamics and PMR. The native gate codes a structural evidence observation as value=1, sigma=0.05. This is not a calibrated probability of semantic truth. No parameters/trust thresholds were changed. For ordinary new answers a proof key commits to exact spans and semantic review edges; the unchanged gate decides admission. Explicit global withdrawal invokes empty active support through the original gate.

A constructed sequence 1941 -> 1948 -> 1956 produced three distinct matched local/parent roots and archive counts 1, 3, 5. Final native state: Psi=0.85, Phi=0.425, Delta=0, trust=0.72, mu=0.65, sigma=0.035355339059327376, PMR=1.3705, mode=open, seal=sealed. These are observed structural diagnostic states, not human comprehension or a confidence estimate. Raw exact native trace is preserved.

Scope boundary: each gate constructs/closes a ReconciledPMR instance. Within-call revision chains are genuinely reconciled; durable independently retractable per-claim roots across calls are NOT implemented. The v0.61 bounded controller ledger tracks emitted output identities in memory, not persistent global semantic memory.

### 4. Evaluation design and measured results

All three configurations use the same source/question, labels, original native PMR and citation requirements. Correct = exact accepted answer and citation, or correct abstention. An unsupported emission is any nonempty answer on a labeled unanswerable case; wrong positive counts emitted but incorrect answers on answerable cases. The inherited comparator outputs were reexecuted and matched archived v0.62/v0.61 decisions for 5,351 reused rows. New 89 controls plus 26 stress cases were constructed development, not independent evidence; both were used in refinement. The 32 new prospective cases were frozen before v0.63 implementation, with 16 answerable and 16 paired unsupported questions from 10 US federal historical source pages. Questions/negatives were authored by the assistant, and source passages were visible to the developer while designing the intervention; thus developer-visible prospective, not a blinded externally authored holdout. Source URL and citation provenance are included. Selected code/model frozen before scoring this corpus; no post-score fitting.

| Evaluation | Cases | v0.61 correct | v0.62 correct | v0.63 correct | v0.63 cited positive | Unsupported v0.61 / v0.62 / v0.63 |
|---|---:|---:|---:|---:|---:|---:|
| Main inherited replay | 4518 | 3539 | 3538 | 3539 | 1253/2232 | 0 / 0 / 0 |
| v0.62 constructed development | 264 | 261 | 264 | 264 | 66/66 | 0 / 0 / 0 |
| Prior adversarial audit | 43 | 27 | 42 | 43 | 13/13 | 15 / 0 / 0 |
| Legacy supplement | 478 | 432 | 432 | 432 | 115/155 | 6 / 6 / 6 |
| Previously exposed v0.62 prose | 48 | 24 | 24 | 25 | 1/24 | 1 / 1 / 0 |
| New v0.63 controls | 89 | 56 | 67 | 89 | 44/44 | 19 / 4 / 0 |
| New stress cases | 26 | 19 | 19 | 26 | 12/12 | 5 / 2 / 0 |
| New prospective prose | 32 | 20 | 20 | 20 | 4/16 | 0 / 0 / 0 |
| Total | 5498 | 4378 | 4406 | 4438 | 1508/2562 | 46 / 13 / 6 |

The selected candidate gained **60 correct decisions and lost zero previously correct decisions** relative to v0.61, and gained 32 relative to v0.62 with zero losses. Three emitted wrong positives and six unsupported emissions on the legacy supplement remain inherited. The main inherited replay still contains 979 noncorrect decisions (977 positive abstentions and two inherited erroneous positive answer strings). Thus preserving 3,539/3,539 previously correct decisions is not the same as 4,518/4,518 correct. Across 2,936 negatives 2,930 are correct; no new incorrect emitted answers appeared.

Method comparison (final code, constructed development only): 89 controls v0.61 56, v0.62 67, claim-local 75, dependency 89. Stress 26 cases respectively 19, 19, 25, 26. Prior audit 43 cases 27, 42, 42, 43. First pilot dependency 84/89, refined two-record 89/89 but 23/26 stress (two inherited-positive losses and one unresolved revision chain); final recursive refinement 89/89 and 26/26. Superseded versions and receipts are retained.

### 5. Failure localization after freeze

Fresh 4/16 correct, unchanged; 16/16 unsupported abstained. Previously exposed 1/24 correct unchanged, 24/24 unsupported abstained (global withdrawal now rejected). Total fresh and reused human-authored source passages are not a homogeneous independent test.

Post-freeze shadow diagnostics on missed answerable cases (shadow only; no authorization changes):

| Source cohort | Misses | No representation | Opaque scope | No query layout | Unresolved context | Shadow proof exists but protected | Zero parsed propositions |
|---|---:|---:|---:|---:|---:|---:|---:|
| New | 12 | 8 | 3 | 1 | 0 | 0 | 9 |
| Exposed | 23 | 19 | 0 | 2 | 1 | 1 | 18 |

These show that claim-local authority engineering alone is insufficient. In 27/35 missed positive questions no complete typed proposition could be parsed anywhere in the passage; new corpora contain apposition, relative/modal clauses, embedded quotation, bare temporal predication, multi-argument predicates, and cross-sentence referents. In one exposed case the shadow reconstructs the correct 1981 mirror completion event, yet inherited authority reports AUTHORITY_UNRESOLVED; it was not emitted. A failed compiler or a broad inherited blocker is not intrinsically contradictory evidence. **No threshold relaxation was attempted.**

### 6. Level 0 controller and integrity

Reused the existing v0.61 in-process LevelZeroController in a bounded JSONL responder. Five live steps passed: initial answer, revocation on ordered correction, new authorized revised answer, revoke on replay of old context, and request evidence. Receipt-protected controller demo includes native traces and verified ledger hash chain. Controller decisions are local software outputs only; no external side effects and no durable cross-session policy or semantic memory.

Reauthenticated all 10,435 prior v0.62 decision receipts. Reverified all 11,096 new v0.63 individually encrypted/authenticated decision receipts (5,498 final evaluation and 5,598 superseded/repeated pilot), including row/corpus hashes and snapshots; 13 recursive chain traces with distinct matched local/parent support roots; 3 tamper, wrong-context, and wrong-purpose rejection checks; one encrypted controller bundle and one localization bundle. Receipt keys remain separate from ZIP; raw plaintext audit fixtures/records are available for reproducibility. Native authenticated envelopes bind contents and context, but are not proof of epistemic truth, origin beyond control of keys, or production cryptographic assurance.

CUDA and Torch unavailable here (no nvidia-smi, no Torch). NumPy 2.3.5 reports AVX2 support; scalar Python + inherited native PMR actually executed, not vectorized/GPU inference. Python 3.12.16 x86_64. Main combined comparator run (v0.61 then v0.62) averaged 11.765 ms; v0.63 extra 1.207 ms (~10.3% incremental over this combined benchmark path), process peak RSS 918,992 KiB (~897 MiB, includes runtime restoration and records). No standalone v0.61-v0.63 latency or LLM speed comparison is inferred.

### 7. Next target: v0.64 Native Recursive Predicate-Argument and Qualifier Attachment

Build from actual RHEA learned semantic layout induction and claim-local ownership, with recursive typed nodes and explicit scope/dependency edges. Compare complete typed layouts, bounded role-grounded recursive modifier/argument attachment, and relation-licensed cross-clause projection. Learn and admit each new structure from diverse annotated supports and adversarial contrasts through native PMR; reject ambiguous attachments rather than suppressing them globally. Distinguish date vs temporal reference vs duration vs qualifier; handle independent quotation within otherwise asserted text without allowing attributed propositions to become narrator facts. Keep protected upstream states separate from genuine contradiction, and allow a new fully grounded claim proof to be investigated rather than reopening authority by fiat. Freeze separately sourced prose *before* candidate evaluation; seek externally authored questions not visible to development for stronger independent claims. Acceptance gates: no inherited correct losses; no new false emissions; eliminate remaining legacy errors as separate audited work; measured rise in correct cited answers on unused natural prose. A meaningful LLM comparison awaits broad representative tasks and matched baseline conditions.

All results reported here refer to executed local bounded research, not theoretical quantum speedup, neuroscience proof, general intelligence, or commercial LLM equivalence. No upstream edits or public publishing.
