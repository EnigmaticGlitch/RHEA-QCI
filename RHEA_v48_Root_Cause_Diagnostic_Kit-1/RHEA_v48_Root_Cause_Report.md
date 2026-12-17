# RHEA-QCI v0.48 — Failure localization and causal investigation
Zadien Labs research audit • 12 December 2026

## Executive finding

The dominant observed failure is the transition from available literal spans to valid scoped role/relationship proofs. The PMR decision gate receives no nonempty support timeline on any of the 59 missed answerable questions. Refit and read-only replay reproduced all 120 production answers, citations and reasons, and all 120 retained candidate-pool digests. All 11 learned rules and the quarantine ledger match their archived forms. No production-file changes were made.

There are three mutually exclusive operational categories on the 59 misses. These identify the earliest measured missing prerequisite, without implying that repairing it alone will recover an answer.

| Earliest measured obstacle | Cases | Share of misses |
|---|---:|---:|
| Correct candidate absent from even the uncapped pool | 7 | 11.9% |
| Candidate retained but none of the seven tested question routes or existing induced bindings generated | 18 | 30.5% |
| Candidate retained and at least one tested route present, but no proof supplied to PMR | 34 | 57.6% |
| Nonempty structural support rejected by PMR | 0 | 0% |
| Total | 59 | 100% |

The tested routes are the v0.41 dependency, v0.42 discovery, v0.43 abstraction, v0.44 induced binding, v0.45 cloze, v0.46 investigation, v0.47 transformation and v0.48 compiler functions (seven handwritten routes plus the induced-rule book). Earlier semantic parsing remains active in the production replay; the route classification does not claim to enumerate every intermediate parse of every earlier module.

## 1. Candidate enumeration — two concrete implementation defects

The original capped generator recalls 53/60 annotated answer/citation pairs. The uncapped generator also recalls 53/60. Increasing the cap on the entire production replay changes none of the 120 answers, citations or reasons. Four of the 59 missed items already have a rank-one correct candidate, and 33 have one within the top 32.

| Enumeration-only intervention | Exact annotated pairs within cap / 60 |
|---|---:|
| Original | 53 |
| Relax scope visibility in shadow enumeration only | 59 |
| Permit a leading currency symbol in shadow span generation only | 54 |
| Both | 60 |

The six scope losses occur at zero-based case indices 1, 9, 31, 35, 105, 113. In v0.34 semantic_context.tag_scope, a full attributed quotation can recursively enter its named scope. Any remaining double or curly quote character causes the entire text to return None. In v0.40 contextual_segmentation.selected_body, this excludes the entire record from the current scope. In v0.45 semantic_hypotheses.generate, a missing selected body is skipped. Thus inline quoted terms and quotations can hide adjacent narrator assertions as well as the quoted text itself. This is a conflation of lexical visibility with permission to assert a fact.

Examples include the quoted term cydippids, the quoted expression divine plan elsewhere in the sentence that contains intuition, the gloss Old Rhine in the western-boundary clause that also names the eastern boundary, and the quoted term kickback in a normative assertion. A valid repair needs range-level ownership and quotation-aware evidence, with a separate candidate-access layer. It must not flatten attributed content into narrator facts. The deliberately relaxed shadow enumeration makes no answer admissions.

Case 88 ($37.6 billion) is visible, but generate begins a span only when word(token) succeeds. The standalone dollar-sign token has no word character, preventing the exact annotated span from being emitted. Allowing that token to begin a candidate recovers the exact amount. Unit symbols, punctuation and offsets must remain part of the span.

The shadow changes are localized diagnostic ablations, not release fixes. Their 60/60 result is span recall on already-seen data. This does not establish 60 correct answers or safe quotation interpretation.

## 2. Question interpretation and relational evidence

| Diagnostic route | Questions with route / 59 misses |
|---|---:|
| v0.45 declarative gap template | 36 |
| v0.48 compiled clause plan | 13 |
| v0.46 investigation plan | 1 |
| v0.47 transformation request | 0 |
| v0.42 discovery plan | 6 |
| v0.43 abstraction plan | 17 |
| v0.41 dependency plan | 0 |
| v0.44 induced rule binding | 0 |
| At least one of these routes | 39 |
| No tested route | 20 |

Counts overlap. Of the 52 misses with an available span, 18 have no tested route and 34 have at least one. Among all 59 missed cases, neither the v0.45 raw cloze alignment nor the v0.48 raw compiled regex matched a scoped source projection at all. These shadow counts test literal template matching before typed-span validation and sentence polarity/contrast vetoes. They do not show that relaxing every guard would be safe, or that no other earlier stage ever proposed an intermediate hypothesis. The production gate instrumentation establishes the actual end of the semantic path.

The inherited v0.44 induction refit processed 3,037 positive and 1,201 negative examples. It proposed 22,206 schemas, 15 met the eligibility conditions, three were dominated, one was vetoed by negative training evidence, and 11 were retained. None of the 11 bound a question in either class of this frozen 120-question sample. PMR vetoed zero at training admission. Existing schema induction generalizes one anchor while retaining exact surrounding literal sequences; this design can obtain reliable agreement on narrow fixtures but generates too few transferable structures.

Representative cases (literal values are available and exact):

| Index | Asked relationship | Source construction | Needed capability |
|---:|---|---|---|
| 26 | Designer of university garden | Garden, designed by Irena Bajerska, was opened on a date | Embedded passive event, preserving its patient separately from opening |
| 14 | Name of an alpine valley | Flows through a valley known as Rhine Valley | Reduced naming clause attached to the correct noun |
| 93 | Virus discovered by Walter Reed | Discovery of yellow fever virus by Walter Reed | Nominal event to ordered actor/patient roles |
| 78 | Date of paper-money experiment | Issued paper money in 1294; the experiment is referenced later in the same sentence | Local event identity and anaphora, with tense and failure retained |
| 58 | Relative land ownership | Approximately fifty percent more in Allston than Cambridge | Comparative quantity with direction, baseline and uncertainty |
| 81 | Space hierarchy inclusion | The theorem says L is strictly contained in PSPACE, another theorem describes P and EXPTIME | Scoped formal relation, nested reporting, no role exchange |
| 103 | What the army catapulted | Mongol army appears in subordinate context; the army catapulted infected corpses | Within-record identity resolution and lexical relation abstraction |

These explanations are human-readable interpretations of the actual question and source, not isolated experimentally confirmed semantic repairs. The accompanying CSV reviews all 59 misses. It links each case ID, accepted values with citation indices, source sentence, objective route/candidate diagnostics and a separate human annotation.

## 3. Native PMR gate — causal boundary test

Instrumented the archived semantic_context.gate without modifying its calculations. The wrapper logs the caller, final and nonempty timeline steps, the native snapshot and output. 132 calls were observed during the 120 original queries. Only the successfully answered committee question submitted a nonempty support timeline. All 59 misses and all 60 unanswerable inputs had zero nonempty timeline calls. The missed queries may return an earlier abstention reason even after the later branch fails; therefore reason labels alone are insufficient for causal localization.

A mechanism-only injection isolates the downstream gate from the semantic interpreter. For each answerable case, supply one annotated literal/citation directly as a purported support. For each unanswerable case, supply its highest-ranked literal span in the same way. Native registry admission assigns structural observation 1.0 and sigma 0.05, as used by the actual gate. The gate runs the inherited ReconciledPMR interpreter and propagation.

| Deliberately supplied support (counterfactual) | Admitted | Trust |
|---|---:|---:|
| Annotated literals on answerable cases | 60/60 | 0.72 in all |
| Top-ranked unsupported literals on unanswerable cases | 60/60 | 0.72 in all |

This is an intervention on a trusted internal evidence interface. It is not an inference benchmark, a production bypass or a proposal to expose that interface to raw candidate input. No injected output is counted as a correct answer or an unsupported production answer. It demonstrates that, given identically coded unique support, the native dynamics regulate the supplied support without an independent semantic entailment check. A stable trust value does not certify the truth of the support content. Making the gate looser would not create a missing proof. Feeding candidate rank directly as structural support would undermine the safety boundary. The production unanswerable set remained 60/60 abstentions.

## 4. Benchmark semantics and annotation limitations

The 59 misses are separately marked by one human review as clear (31), qualified (16), or needing review (12). These labels are subjective and neither independently adjudicated nor new gold labels. No case was removed and exact scoring remains unchanged (1/60 cited and 0/60 unsupported). Examples: source says longest suspension bridge while the question asks longest bridge; a question asks a particular year at exactly $10 while its source says a decade and less than $10; a replacement relation uses a pronoun in a different sentence from its annotated names; perhaps 40,000 is not a categorical death toll. A robust test should model qualification, role, assertion ownership, uncertainty, legitimate alternative answers and intermediate dependencies separately. Some abstentions may therefore be defensible, though they remain misses under the frozen extractive scoring.

## 5. Recommended next implementation sequence

1. Separate immutable character/token visibility, scoped claim ownership, and fact admission. Use a recursive context graph with explicit attribution edges and inline quotation/mention spans. Preserve original offsets and quoted content without leaking nested instructions or assertions. Add unit-bearing numeric spans. Define separate visibility and admission tests.
2. Introduce native relational frames and independently typed variable bindings. Induce transferable predicate/argument relations from positive and contradictory evidence across distinct lexical contexts. Retain scope, direction, polarity, modality, time, units and supporting sources as constraints. Embedded clauses, nominalization, coordination and context identity need first-class compositional handling. Use RHEA-UCM/PMR for proof-state reconciliation, independent evidence and later corrections. Preserve the existing proof gate while testing induction.
3. Instrument every stage with typed reasons and counters (selected scoped view, generated span, question frame, candidate binding, constraint satisfaction, proof timeline, PMR state, decision and citation). Use separate development and fresh topic/passage-screened data; require nonzero new verified generalization, retain all historical correctness, report unsupported responses and failures. Run original OPEC/role-swap and nested prompt regression controls. Include annotation-review metrics separately from official scores. Avoid repeatedly treating a used holdout as independent.
4. Use counterexample-driven testing of the learned mappings. Deliberately swap actors/patients, reverse comparison, change exact vs approximate value, negate scoped predicates, change time, alter quoted ownership and change typed relation. Candidate ranking remains search only. Independent provenance and entailment checks must precede root admission.

No v0.49 production implementation was attempted during this diagnostic turn. It is appropriate to proceed with the first two targeted changes only after fixing the causal instrumentation and freezing a new evaluation.

## Reproduce

Use the original v0.48 kit (SHA-256 0523a4d68ebd5273279c9f8e0039c71d07038b711b130ba510f3bf499c6600b8), Python 3.12, cryptography, patch and writable /dev/shm or temporary storage. Extract the original archive privately and keep it unchanged.

From this investigation directory, run:

    python -B diagnose_v48.py --kit /path/to/extracted/v48 --out /path/to/new/diagnostic_directory

Use an empty output directory because the diagnostic key is created exclusively. The script bootstraps the original preserved audit, refits the original rulebook, captures actual PMR calls, reruns with the span cap removed and executes the separate injection test. It never writes the original production results or key. The stage/constraint diagnostics are produced by executing the original functions and comparing exact spans post-scoring.

    python -B scope_currency_probe.py --kit /path/to/extracted/v48 --out scope_currency_probe_v48.json
    python summarize_diagnostics.py
    python -B diagnose_v48.py --kit /path/to/extracted/v48 --out . --verify

The summarize script expects the diagnostic ledger, scope probe and provided manual notes in its own directory. The final command authenticates the 120 encrypted diagnostic receipts with the separate diagnostic key, and rejects ciphertext alteration and a wrong context. The report and reviewed CSV are derived research data, not the original receipts; see the manifest for integrity verification. The original 3,123 encrypted v0.48 receipts and original model are unchanged. No CUDA device was exposed; the native symbolic interpreter used CPU. No external semantic model or parser was introduced. SQuAD 2.0 source and attribution are retained in the original kit (Rajpurkar, Jia and Liang; CC BY-SA 4.0). This diagnostic is based on the already-used public holdout, so neither scope ablation nor annotation review is a fresh evaluation.

Authenticate the additional derived artifacts with the same privately stored diagnostic key:

    python -B authenticate_bundle.py --kit /path/to/extracted/v48 --verify

A repeat of the causal replay yielded a byte-identical ledger. The sealed bundle manifest protects twelve investigation files, including the shadow probe and manual review. The manifest is authenticated by the diagnostic key, which is supplied separately.
