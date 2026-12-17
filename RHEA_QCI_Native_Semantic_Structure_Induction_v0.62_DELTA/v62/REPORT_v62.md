# RHEA-QCI v0.62: Native Semantic Structure Induction

**Zadien Labs | Paul M. Roe research program | December 13, 2026**  
**Experimental candidate frozen; promotion declined.** The v0.55 frozen research baseline, v0.56 selected research baseline, and all v0.57–v0.61 experimental checkpoints remain available. v0.61 remains the immediate comparison checkpoint. No upstream repository was modified.

## 1. Research question and result

Can the recovered RHEA-UCM/PMR architecture acquire a reusable proposition grammar from grounded examples, compose different learned source and question structures, and submit its interpretation to native authority without relying on a pretrained language model?

A bounded supervised acquisition mechanism now works. It learns 22 source/question layouts from 66 constructed positive examples with explicit actor, patient, predicate and time span annotations. There are 111 constructed negative training contrasts. The full frozen experimental candidate adds three correct controlled answers and corrects 15 unsafe inherited decisions in a new adversarial development audit. It does not add any correct answers on the fresh natural-prose evaluation. It also introduces one false abstention on the inherited 4,518-case replay. Accordingly, the candidate fails the promotion gate. These are engineering and scientific results, not evidence of broad intelligence, autonomous language learning or LLM replacement.

## 2. Continuity and native architecture

The actual research lineage was recovered from the v0.56 parent and the v0.57, v0.59 (including v0.58), v0.60 and v0.61 deltas. The original nested restoration harness verifies the required hashes and reinstates the earlier interpreter and PMR hierarchy. All 4,723 v0.61 encrypted receipts were authenticated again, and the v0.61 archive member contents remained identical. The current run re-executed every parent decision in the inherited 4,518-case audit and required exact agreement with the recorded v0.61 answer and citation.

The audit identified two important predecessors. v0.44 already learns paired source/question relations with one shared anchor and an answer placeholder. v0.50 already induces transitions between handwritten relational operators. v0.62 extends this existing native program to independent, typed role variables and learned complete layouts on both sides. It does not claim to have invented induction anew.

Native authority remains the original `semantic_context.gate` over `ReconciledPMR`, `native_pmr` and the recovered RHEA interpreter. Native observations execute the original Psi, Delta, Phi, Bayesian and PMR procedures. In the inherited grammar, Psi uses a weighted current observation and preceding Psi (0.85/0.15 in this path); Delta measures change; Phi uses the configured weighted equilibrium; Bayesian estimation updates the estimate and precision according to the recovered implementation. The gate uses the existing trust floor 0.50, open PMR state and fresh local evidence for propagation. The encoded support observation is 1.0 with sigma 0.05. Those are structural diagnostic values, not estimated probabilities that an English interpretation is true. No trust threshold or canonical inherited equation was rewritten. See `architecture_audit/NATIVE_ARCHITECTURE_AUDIT_v62.md` and the module hashes in that directory.

## 3. Method

### Learning and representation

Given source string S and question Q, the training record provides exact character intervals for role fields from {actor, predicate, patient, time}. A source may omit an actor or patient where the construction provides no such role. The constructor validates token boundaries, nonoverlap, source assertion status, date type, named role agreement and the inherited inflection relationship. It replaces each labelled span with its role variable and preserves all intervening literal tokens. Examples with the same projected layout form a rule group. A rule must be supported by at least two distinct sources and at least two values for every role; duplicates cannot establish independent support. The final constructed set gives three groundings per layout, with variation in names, verbs and dates.

For example, the mechanism can acquire a source schema `$patient was officially $predicate by $actor in $time` and a question schema `when was $patient $predicate by $actor`. The date answer is projected from its original span. It also composes separately learned complete source and question layouts through role identity instead of requiring the original training pairing. Inherited morphology is used for the predicate, not embeddings or a learned synonym model. As a direct illustration of the distinction from single-anchor matching, matching both participant strings is insufficient: their typed actor/patient assignments must match.

Every admitted rule receives a native PMR proof with its rule identity as value. The proof commits to all supporting example hashes and training source indices. Before admission, each rule is checked against the constructed negative training contrasts. The negative screen is a bounded, per-rule check; it does not prove the safety of every future composition. The labels and templates are explicitly researcher constructed. The system learns variable layouts and admits an update; it does not discover semantic role labels autonomously or infer general grammar from unannotated text.

### Inference and reconciliation

The matcher enumerates bounded token partitions; it requires complete coverage for the selected typed method. Internal punctuation and unlabelled content remain part of the layout. Exact role identity, a licensed predicate relationship, a single original date span and inherited scope ownership are necessary. Search exhaustion returns an unresolved state. Candidates carry scope, model/rule IDs, original source and query role spans, source hash, date span and witness references. Only positive, plain claims are admitted by this extension; polarity is enforced by vetoes rather than a general learned polarity calculus.

Candidate event identity is reconciled before entering PMR. Genuinely complementary identical interpretations can contribute several source dependencies; competing roles/dates remain ambiguous. Unmatched related claims are veto evidence. A single supporting claim may use no secondary anchors. In a multi-source proof, additional supporting source indices enter the inherited `anchors` field, which binds their text to the authenticated observation. The gate still represents these dependencies as a single structural observation, not independently retractable PMR roots for each semantic role.

### Final output review

Initially the new mechanism only investigated missing representations. The independent development audit exposed 15 unsupported inherited outputs, including later date conflicts, nonassertive rehearsal scenarios, and source text phrased as a question. The final candidate supplements the old output path with a typed review. A complete learned witness licenses review of related unresolved evidence; explicitly nonassertive source envelopes can also veto an answer. Revocation of output permission uses an empty-support native gate result. It cannot emit a new answer or change the trust floor. The original PMR gate is per-call; durable cross-call root revocation and complete event revision semantics remain unimplemented.

## 4. Executed method comparison

All comparisons use the same respective development data and the same inherited authority gate. The final comparison shares the final output-review policy across methods, so the ablation isolates new representation formation rather than claiming independent output-review improvements for each method.

| Method | Correct decisions / 264 | Unsupported / 198 | Direct representation correct / 264 | Audit correct / 43 | Direct audit representation correct / 43 |
|---|---:|---:|---:|---:|---:|
| v0.61 parent | 261 | 0 | not measured | 27 | not measured |
| Exact memorized forms + review | 261 | 0 | 198 | 42 | 30 |
| Untyped role membership + review | 249 | 15 | 249 | 41 | 37 |
| Complete typed layouts + review | 264 | 0 | 264 | 42 | 39 |
| Partial matching + review | 264 | 0 | 264 | 42 | 35 |

Direct representation is a diagnostic of matches before the native output gate, not a count of authorized answers. Untyped matching was rejected: 15 actor/participant swaps generated unsupported answers in the expanded controls. Complete typed layouts were selected for the frozen evaluation because they retained the controlled gain and outperformed partial matching at the representation stage of the adversarial audit. The partial comparator was not promoted even though the final output totals tied.

The initial 216-case pilot (18 learned layouts) gave parent 210 correct, exact 210, untyped 201 (12 unsupported), typed 213, partial 213. Three source-explicit `the year 1964` style outputs were counted as strict-format errors in that pilot. For the enlarged development fixture only, an equivalent source year phrase is explicitly listed as an accepted alternative. The original labels, results and code are preserved. The fresh holdout and inherited case labels were not relaxed. An intermediate 43-case fallback-only audit remained 27/43. Adding output review raised it to 40/43; refinement of modifier-versus-entity ambiguity raised it to 42/43. Earlier pilot source snapshots match their receipt hashes.

## 5. Frozen benchmark results

| Evaluation | Cases | v0.61 correct | v0.62 correct | Unsupported v0.61 -> v0.62 | Status |
|---|---:|---:|---:|---:|---|
| Constructed development | 264 | 261 | 264 | 0 -> 0 | +3 cited answers |
| Independent adversarial development audit | 43 | 27 | 42 | 15 -> 0 | +15 correct abstentions |
| Full inherited regression | 4,518 | 3,539 | 3,538 | 0 -> 0 | one lost correct answer |
| Reused v0.57–v0.61 supplemental controls and exposed prose | 478 | 432 | 432 | 6 -> 6 | unchanged |
| Fresh federal prose + constructed contrasts | 48 | 24 | 24 | 1 -> 1 | unchanged |
| Total recorded decisions | 5,351 | 4,283 | 4,300 | 22 -> 7 | +18 correct, -1 correct |

The aggregate combines different, partly reused datasets and is not a single independent accuracy estimate. Within these 5,351 records, the frozen candidate gave 1,446/2,490 correct cited positive decisions, 2,854/2,861 correct negative decisions, three wrong emitted positive answers, and seven unsupported emissions. All remaining wrong emitted answers were inherited. No newly wrong positive or unsupported emission was introduced in these final runs. The main inherited subset is 1,252/2,232 correct cited positives and 2,286/2,286 correctly rejected negatives; two inherited positive errors remain. Of the 4,518 replay decisions, 4,517 answer/citation pairs match v0.61. The acceptance requirement was preservation of all previously correct decisions, so the candidate fails it despite the high overlap.

### Prospective design and result

The separate prospective dataset was frozen at 2026-12-13 04:12:57 UTC before candidate fitting. It contains selected human-authored source sentences from eight federal agency pages (NARA, NASA, NOAA, NPS and USGS), 24 assistant-authored answerable questions, and 24 assistant-constructed unsupported contrasts. It is not an independently human-authored question benchmark, and the excerpts are selected sentences rather than uniformly contiguous document samples. The case bytes were withheld from implementation development. A scripted exact normalized string/URL overlap check compared 53,310 historical extracted strings and found no exact passage or URL overlap. This supports corpus disjointness at that level, not a guarantee of topic or paraphrase independence. Positive gold spans were mechanically checked. The frozen manifest identifies every passage, agency, retrieval URL and annotation; no labels were tuned to final outputs.

The implementation and learned model were frozen at 2026-12-13 13:55:50 UTC, before opening the case contents for evaluation. SHA-256 identities are in `freeze_v62.json`. The final replay got **1/24 correct cited answerable questions (4.17%) and 23/24 correct abstentions (95.83%)**, identical to v0.61. There was one inherited unsupported output after explicit passage-wide withdrawal of dates. The new compiler formed no admissible candidate on this set. Its representation diagnostic classified 21 of the 24 answerable cases as `AUTHORITY_UNRESOLVED` and three as `NO_REPRESENTATION`. Broad paragraph-level vetoes block semantic investigation when an unrelated clause contains modal/temporal/negative markers. That diagnosis does not demonstrate that all 21 blocked questions would be solvable if the guard were removed. Many natural clauses also require structures not covered by the learned grammar (subordination, multiword predicates, local temporal qualifiers, coordination, and discourse references).

### Concrete false abstention and correction failure

Inherited regression case 1544: `Cedar Hall opened in 1902.` Followed by `The opening year of Maple Hall was corrected from 1902 to 1904.` Asked when Cedar Hall opened, v0.61 correctly returns 1902 from source 0. v0.62 returns no answer. Its unmatched-evidence check treats a shared date as sufficient reason for suspicion despite the explicitly different referent. This demonstrates precisely why correction scope must attach to proposition identity instead of temporal string overlap. It is not a valid reason to weaken the trust threshold. In the development audit, the candidate also abstains on `Read 1957 as 1958.` rather than licensing the revised date; the stale date is no longer emitted, but the positive correction remains incomplete. The prospective passage-wide date withdrawal escapes the restricted inherited-output reviewer because that earlier answer lacks a matching new complete learned witness. All three failure modes are retained for next-version work. There has been no post-holdout tuning of the frozen candidate.

## 6. Level 0 and model lifecycle

The JSONL interface invokes actual parent inference and the frozen new mechanism; it emits answer, citation, authority, action, representation state, model identity and hash-chained state. The existing v0.61 controller is reused and its ambiguity-state mapping is extended. Five actual session scenarios passed: learned answer authorization, correction-driven output revocation, rejection of identical revoked proof replay, disambiguation of competing propositions, and a request for more evidence. No external tools or physical actions are exercised. This is a bounded local software controller, not a generalized controller or conversational language generator.

An explicit supervised update added one learned layout using two added grounded examples, producing a separate 23-rule test model. Native PMR admitted the update. An encrypted local model journal activated the prior and updated models, rejected implicit old-model replay, and allowed an explicit rollback restoring exactly the prior model bytes. A diagnostic demonstrated `NO_REPRESENTATION -> PROOF_CANDIDATE -> NO_REPRESENTATION` across update and rollback. The 23-rule test model is not the frozen 22-rule evaluated model. The journal can verify an externally pinned head; it does not supply an external monotonic counter or guarantee against an attacker replacing the entire store with a valid earlier snapshot. Supervision is still required for new language layouts.

Twenty integrity/model/controller checks passed, plus five controller session steps. Tests included authenticated model reload, changed ciphertext, wrong key/context/purpose, forged model/rule/source/role provenance, unlicensed or invalid grounding, an unexpected active model ID, stale journal head and explicit rollback. Receipt verification separately rejected three tamper/context/purpose tests.

## 7. Timing and cryptographic verification

Execution host: Linux, Python 3.12.16; original runtime backend detectors reported CUDA unavailable, Torch unavailable, NumPy AVX2 capability available. The symbolic matcher and native grammar/PMR path execute scalar Python/math on CPU. AVX2 capability is not a claim of measured AVX2 acceleration for this inference path. No GPU or local RTX 4090 benchmark was executed.

The final inherited regression reported parent mean 42.07 ms, candidate mean 44.80 ms, median 26.17 ms, p95 150.87 ms and peak process RSS 890.69 MiB. The measured incremental mean cost was 2.73 ms (6.5% of parent mean). Processes were run in a shared workspace, with concurrent development/evaluation jobs, so timings are descriptive and order/load dependent, not controlled throughput or cross-platform superiority results. The prospective set with longer and more complex supplied text had mean 615.43 ms and p95 1264.13 ms. Bootstrap is outside recorded per-case timers. RSS is peak process memory, not the memory footprint of learned rules alone.

The independent verifier decrypted and checked 10,435 decision receipts byte-for-byte: 5,351 final records and 5,084 pilot/repeated records. The pilot count includes a completed earlier-code 4,518-case replay; it is not extra independent test data. Four model artifacts (three distinct model identities, including one duplicate snapshot) and the integrity/controller result bundle were authenticated. All recorded code hashes match their preserved snapshots. A superseded replay had a stop request recorded but completed; it is retained as a pilot. The 32-byte receipt key is delivered separately. Public audit plaintext is retained to support independent scoring; encrypted model/decision records use the recovered RHEACryptoMethod. Authentication establishes recorded-byte integrity under the tested key and associated data; it does not establish linguistic truth, independently validate the full architecture's 44 equations, or prove production security.

## 8. Research decision and next target

Retain the native typed induction, versioned update and rollback mechanisms as experimental primitives. Withhold promotion of the complete v0.62 candidate because it loses one previously correct inherited decision and shows no generalization gain on the prospective test. Maintain complete frozen artifacts, including the rejected/partial variants, source hashes, known errors and receipts. The research priority remains an all-native RHEA inference runtime: no pretrained transformer, embedding model or external semantic parser was introduced. Assistant participation was used to engineer code, construct labelled training data and prepare questions, not as a runtime inference dependency. No matched current LLM benchmark, generative language capability, brain simulation, quantum speedup or general intelligence claim is established here.

**Proposed v0.63: Native Recursive Claim-Local Authority and Semantic Dependency Formation.** Separate paragraph-wide context from local assertion authority; produce typed relations for actor, action, object, temporal attachment, source scope and revision targets. Corrections must affect the proposition they actually revise. Preserve unresolved clauses as specific hypotheses instead of treating every nearby marker as a global veto or silently skipping the clause. Develop scope-bound negation and contradiction processing, phrase-level predicates, dependent event qualifiers, and a typed revocation/correction transition that supports both explicit local corrections and passage-wide withdrawals. Use the recovered native PMR dependency and reconciliation mechanisms, keeping authority changes auditable. Controlled and independent prose must be evaluated separately. A new unseen corpus must be frozen before fitting, and any future candidate must preserve all previously correct inherited decisions, reduce the actual unsupported-emission rate and improve answerable-prose coverage. The v0.62 prospective set becomes exposed development data for v0.63.

## 9. Reproduction and provenance

Package is a delta, not a standalone replacement runtime. See `README_DELTA.md` for parent archive hashes, restoration, verified model loading, bounded JSONL demonstration and non-overwriting replay. `verification_v62.json` is the independent receipt-check output. `prospective_manifest_v62.json`, `prospective_sources_v62.json` and the case file document source provenance; source URLs are retained as supplied by the independent retrieval track. No actual public posting or upstream repository modification was performed.
