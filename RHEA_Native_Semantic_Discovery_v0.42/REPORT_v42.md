# RHEA-QCI v0.42 — Native Semantic Discovery
Zadien Labs research build | 2026-12-10

## Objective and architecture
Extend the v0.41 semantic dependency system with dynamically instantiated predicate candidates, not a pretrained language model, external dependency parser, embedding store, or a replacement for RHEA-UCM. The parent ZIP is embedded unchanged and its hash plus earlier release hashes are checked by the audit. The audit reconstructs the archived source tree in temporary RAM-backed storage and imports actual inherited RHEA modules.

Pipeline: prior authority → scoped segmentation → question slot plans → morphological candidates → source role matching → polarity / conflict / ambiguity / correction checks → source-span provenance → existing semantic_context.gate and ReconciledPMR. Positive prior decisions are retained; previous support later revoked or governed referential hypotheses cannot be resurrected by discovery. Explicit correction and identity protocols remain the authority of the existing stack.

For scope S and evidence horizon h, let P(q) be the admissible structural question plans, F(p) the finite observed/generated surface forms of a predicate, and C(p,S,h) the exact role-matching candidate frames extracted from visible source segments. A discovery result is admissible only if exactly one plan has proof, all matching frames are affirmative, no related opaque clause or alternative-account marker is present, and the normalized candidate answer set has cardinality one. Otherwise abstain. The selected candidate must be an exact substring in its scoped segment, with original source index and segment span. Body-local value offsets are first literal occurrence, not a guaranteed syntactic token alignment when a value repeats. The native gate processes each source prefix; duplicate selected evidence does not generate a new root. Thus a proof can be revoked on late conflict while historical horizons remain queryable. No new UCM equation or physical quantum/relativistic claim is made; the inherited memory/trust machinery is executed as implemented.

New implementation uses Python standard-library lexical/structural processing and inherited RHEA runtime. Finite inflection rules are not a general morphological analyzer. No CUDA kernel is needed for these small sequential symbolic trials; no GPU available on this host. Native crypto provider is inherited and uses its existing cryptography backend, not PyCryptodome and not a newly designed cipher.

## Evaluation
The archived v0.41 results are the previously executed comparator for inherited cases; v0.41 was also directly rerun for new discovery controls and external cases. Correct means exact answer AND annotated sentence index; abstention is correct for unanswerable cases. No aggregate accuracy is evidence of general understanding. Synthetic controls were authored during development; the 450-question archived prose set and 12-question prior external set were used as development/regression evidence.

| Evaluation | v0.41 | v0.42 |
|---|---:|---:|
| New controlled discovery | 20/33 | 33/33 |
| Inherited cases | 1394/1628 | 1395/1628 |
| Controlled role-swap | 192/192 | 192/192 |
| Original OPEC | 2/2 | 2/2 |
| Archived answerable prose | 2/225 | 3/225 |
| Archived unsupported answers | 0/225 | 0/225 |
| Prior external correct cited | 0/7 | 0/7 |
| Prior external unsupported | 0/5 | 0/5 |
| New external correct cited | 0/8 | 0/8 |
| New external unsupported | 0/15 | 0/15 |

Overall 1443/1684 correct; 625/866 answerable exact cited; 0/818 unsupported; zero runtime failures. Aggregate heavily dominated by engineered controls. Inherited result changed only one correctness outcome (previous abstention, now John Houghton with annotated support). One incorrect but answerable archived answer remains from earlier logic. New controls include novel predicates, active/passive, agentless no-invention, scopes, negatives, modality, conditionals, ambiguity, historical horizon, duplicates, alternative accounts and role swaps. 55 identity/hypothesis/segmentation/dependency/discovery invariants passed. During development the first version incorrectly resurrected a revoked hypothesis and another version answered an unresolved elliptical alternative date; these were corrected before external evaluation.

Mean v0.42 query time 3.849 ms overall, archived prose 2.336 ms, new external 2.176 ms; excludes receipt sealing, extraction/setup, comparator runs. Prior archived overall mean 3.408 ms on earlier run, not contemporaneous or matched performance proof. Peak memory not measured. No transformer comparison rerun. Earlier relation-study results (161/225 cited and 122/225 unsupported) are a different historical operating point; do not conflate with this conservative lineage.

## Novel external sample and limitations
The independently authored SQuAD 2.0 sample contained 32 items, initially 16 answerable/16 unanswerable. Screened by ID, normalized passage equality/containment and >=0.92 SequenceMatcher similarity against the archived and prior external sets, also rejecting malformed annotations. 23 retained: 8 answerable, 15 unanswerable; nine excluded. Frozen raw and case hashes, source pin, selection and implementation hash are in external_new_manifest.json. Rules frozen before scoring this sample; no post-evaluation tuning. Screening is not a guarantee of historical non-exposure. Small, convenience sample, not population inference or a public benchmark ranking.
All eight answerable external items abstained: three unsupported grammar, three discovery no proof, two compositional graph. Consequently the intended broad prose generalization objective is not met. The controlled accomplishment is a narrowly bounded expansion, not a general language interpreter. Next target should be evidence-grounded semantic decomposition of complex questions and multi-clause natural prose, with separately frozen broader external evaluation and explicit safety/liveness acceptance thresholds. Do not promote to general release.

SQuAD 2.0 data attribution: Pranav Rajpurkar, Robin Jia, Percy Liang; https://rajpurkar.github.io/SQuAD-explorer/ ; sample source https://raw.githubusercontent.com/ayaqen/ai-systems-skills/a291326562b46c6d534d233a6f18400c43e91a99/labs/data/squad-sample.json ; source metadata identifies CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). Included derived external fixture is distributed under the same data license; modifications include screening, punctuation segmentation and span-to-sentence mapping.

## Reproduction and security
Extract archive in a private directory on a Linux Python environment with inherited dependencies, patch utility and /dev/shm available. Run python audit_v42.py; it reconstructs parent lineage and emits results, receipts and a fresh dedicated audit root key. Do not rerun over original evidence if preserving its key/receipts. To verify delivered evidence place the separately delivered RHEA_v42_Receipt_Key.bin next to the audit and run python audit_v42.py --verify. All 1684 encrypted receipts independently authenticated and replayed, and both tampering and wrong-context use rejected. This verifies receipt integrity, not semantic truth or external signature. Key omitted from archive intentionally. Raw results/fixtures are plaintext reproducibility artifacts containing public/synthetic data; protect the audit key separately. No production key or private user data included. No repository modification.
