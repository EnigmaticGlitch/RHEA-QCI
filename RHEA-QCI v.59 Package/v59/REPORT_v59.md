# RHEA-QCI Native Meaning Construction — v0.58 → v0.59 Research Report

**Zadien Labs | Reproducible research continuation | 12 December 2026**  
**Release classification:** v0.55 frozen; v0.56 selected research baseline; v0.57 experimental authority-state differentiation; **v0.58 and v0.59 experimental, not general-purpose language-understanding releases**.

## Abstract

This research extends the existing RHEA-UCM/PMR temporal factual-answering prototype with two **native, source-bound semantic constructors**, without any transformer, pretrained language model, pretrained embeddings, external semantic parser, answer-key lookup, or change to the PMR admission gate. The constructors derive typed propositions from source sentences, constrain argument identity and polarity, handle some contextual/temporal variations, and submit a traceable cited proof to the original native PMR authority evaluator. The objective is to infer **who did what to whom, when, and with which evidence**, not to guess an answer from lexical similarity.

The **4,518-case inherited audit was re-executed end-to-end** under the final source hashes. v0.59 retained every previously correct decision and gained seven more correct cited answers relative to v0.58; across 2,286 unsupported cases, it emitted **zero answers**. The separate **previously unseen 14-question SQuAD-derived positive holdout produced 0/14 correct answers**, while all 11 actor-swap negatives were rejected. The result supports safer **bounded temporal semantic construction**, **not general comprehension of unfamiliar prose**. This failure to generalize is the primary outstanding research finding.

## 1. Recovery and non-destructive hierarchy

```
RHEA-UCM native runtime (recovered v0.56 parent archive)
└── Recursive contextual evidence and memory ownership
    └── Selected v0.56 atomic event formation and answer pathway
        └── v0.57 typed authority-state distinction (unchanged)
            ├── v0.58 native source-bound event graph (experimental)
            │   └── Existing native PMR evaluator, unchanged
            └── v0.59 compositional role-span constructor (experimental)
                └── Existing native PMR evaluator, unchanged
```

Implementation files: `v58/native_meaning_graph_v58.py`, `v58/probe_v58.py`, `v59/compositional_span_v59.py`, `v59/probe_v59.py`. Evaluators and authenticated receipts are separate from source code. Original v0.55/0.56/0.57 files and upstream GitHub repositories were **not edited**. Both changes are research adapters, not yet incorporated into an installed RHEA-QCI production engine.

**Native source hashes** (SHA-256):

- Frozen v0.56 archive: `c7ad9415b64d2c7d730d4b7dc95750f91a9dd8891c6888a6883eca429611e227`.
- v0.58 semantic graph: `8ab44f07bbf164764c6c3469ca98b4c3b4e4f076b566ac21219b6f021fd9306c`.
- v0.59 compositional span: `7beb18e149159971fc12801c762f258b5f41f737c58cad41cb08c74b42c71f42`.

## 2. Functional meaning-representation model

Given a source sequence \(S=(s_1,\ldots,s_n)\), question \(q\), and a recursively owned context \(C\), the constructor forms candidate proposition records:

\[
 e=(\text{actor},\text{predicate},\text{patient},\text{temporal span},\text{polarity},\text{scope},\text{provenance}).
\]

A proposition requires original-source character-span support for roles and temporal arguments. Verb matching is intentionally restricted to inflectional morphology; **semantic synonym equivalence is not invented**. v0.58 additionally tracks explicitly introduced acronym/entity aliases and structural decomposition. v0.59 adds query-conditioned **alignment** of complete actor, verb, and patient spans within a bounded source clause; this aligns existing evidence but cannot add missing facts. Literal matching is not sufficient for authority: it is a proposal for reconciliation.

For a candidate \(e\), define a conservative acceptance predicate:

\[
 W(e,q,C) = I_{\text{literal roles}}\ I_{\text{predicate inflection}}\ I_{\text{temporal ownership}}\ I_{\text{context scope}}\ I_{\text{affirmative polarity}}\ I_{\text{no unresolved rivals}},
\]

where \(I\) is 0/1. Unknown attachment, implicit anaphora, contradictory dates, quoted assertions, uncertain modalities, source corrections, or unlicensed role transformations invalidate candidate witness formation rather than lowering a trust threshold. If \(D(q)\) is the set of distinct admissible temporal values, the output condition is:

\[
 |D(q)|=1\ \wedge\ \operatorname{PMR}_{\text{native}}(\operatorname{proof}(D(q),C))=\text{admit}.
\]

A diagnostic ambiguity measure can be expressed as \(H_D=\log_2 |D(q)|\) for nonempty \(D\); v0.58 records a discrete entropy diagnostic across its candidate timeline, whereas **v0.59 does not implement a general continuous dynamical semantic field**. These equations describe the actual Boolean witness/authority behavior. They are **not a demonstration of QCI quantum computation** or the full canonical RHEA-UCM mathematical architecture.

### Direct answer, not merely ingestion

The experimental output path is real: ingest source → compile candidate events → resolve and veto conflicts → construct a cited temporal proof → request native PMR admission → emit a **specific extractive date and source index** or abstain. It does **not** synthesize general conversational explanations. Correctness of the output must not be conflated with the existence of an output channel.

## 3. Methods and provenance

### Retained inherited audit

The archived v0.56 replay of **4,518** questions was evaluated in multiple bounded batches, each reproducing the exact selected-v0.56 answers. Separately, every v0.59 run compared its embedded v0.58 answer to the **authenticated frozen v0.58 output** at the same case index. The final v0.59 code SHA is identical across all five inherited batches. Original output authority and citation indexes were preserved; seven newly emitted answers passed the **unchanged native PMR proof check** and exact source-substring check.

### Development material

- v0.58: 76 created development cases; source-bound graph improves 63/76 → 73/76 exact decisions.
- v0.59: 24 controlled new cases, including role swaps, aspectual qualification, passive actors, implicit negation, quoted/conditional sources, correction, competing dates and dependent coordination; v0.58 18/24 → v0.59 **24/24**.
- The first SQuAD-derived natural set was frozen before any v0.58 execution, then inspected during v0.59 development: 24 human positives plus 14 constructed actor-swap negatives. Its v0.59 results are **post-exposure development evidence**.
- An additional set of 14 SQuAD-derived human positives and 11 mechanical actor negatives was frozen before final v0.59 execution, with SHA256 ID ordering and textual/context overlap exclusions. This is the **separate test**. Topics overlap with older corpora in some instances; contexts/questions are disjoint from the explicitly checked corpora, not a guarantee of global novelty.
- The former 40-question human-authored fresh set was already consumed by prior releases and is reported as an **exhausted benchmark**, not independent evidence.

The SQuAD human questions are credited to the original SQuAD dataset under its relevant CC BY-SA terms. Constructed actor-swap controls must not be described as authentic human-written unsupported questions. Source paragraphs and original answer spans are preserved for local audit; no gold answers are provided to the inference routines.

## 4. Final measured results

### 4.1 Inherited RHEA audit (same 4,518 cases)

| Metric | Selected v0.56 | v0.58 | Final v0.59 |
|:---|---:|---:|---:|
| Total correctly decided | 3,529/4,518 | 3,532/4,518 | **3,539/4,518** |
| Answerable questions correctly cited | 1,243/2,232 | 1,246/2,232 | **1,253/2,232** |
| Unsupported questions correctly abstained | 2,286/2,286 | 2,286/2,286 | **2,286/2,286** |
| Lost previously correct decisions | — | 0 | **0** |
| Newly unsupported answers | — | 0 | **0** |
| Additional correct decisions vs preceding version | — | +3 | **+7** |

Two inherited answerable-case outputs remain incorrect (unrevised indices **1,045** and **1,135**). Thus the 1,255 emitted answers are **not all correct**. These failures are not masked by perfect abstention over the *unsupported-question subset*. Accuracy is heavily affected by abstention and should be reported separately from coverage.

### 4.2 Natural-prose and controls

| Test group | Prior | Experimental | Independent of development? |
|:---|---:|---:|:---|
| v0.58 controlled development (76) | 63 | **73** | No |
| v0.59 newly constructed controlled cases (24) | 18 | **24** | No |
| First SQuAD temporal positives (24) | v0.58: 0 | v0.59: **3** | **No** for v0.59 |
| First constructed actor negatives (14) | 14 | **14** | No for v0.59 |
| **Second SQuAD temporal positives (14)** | **0** | **0** | **Yes, new disjoint questions** |
| Second constructed actor negatives (11) | 11 | **11** | Yes, newly frozen constructions |
| Exhausted human-authored positives (40) | 1 | **3** | No |

**Primary finding:** No measured improvement on the 14 independent human-authored answerable questions. The semantic machinery presently shows controlled and some replay improvements but fails to acquire generally portable sentence/event representations across new authoring styles. This is the limiting objective, not a trust-calibration problem.

### 4.3 Runtime and memory

| Metric (full pipeline, not isolated semantic module) | v0.58 | v0.59 |
|:---|---:|---:|
| Mean per case | 13.44 ms | 13.41 ms |
| Median | 7.68 ms | 7.17 ms |
| p95 | 39.19 ms | 39.33 ms |
| p99 | 82.46 ms | 83.68 ms |
| Peak process RSS, v0.59 batches | — | about **1,073 MiB** |

The measurements include original RHEA engine construction, v0.56 and v0.57 layers, v0.58 fallback, v0.59 reconciliation, and any warm-up effects. They were collected in separate runs and **do not support a robust speed superiority claim**. Environment: PyTorch `2.10.0+cpu`; CUDA unavailable. No CUDA or AVX2 acceleration was claimed, and the symbolic source grammar used the CPU fallback. Quantitative throughput/latency benchmarking under an RTX GPU remains untested.

## 5. Unsafe variants detected and rejected during development

The initially permissive span constructor repeatedly violated decision integrity. These were **real discovered regressions, not hidden discarded fixtures**:

1. **Active/passive inversion:** `Amir was assisted by Theo` was misread as `Amir assisted Theo`. An early 1,000-case batch made **48 unsupported admissions**. The revised rule enforces the direction of passive patient/`by`-actor roles.
2. **Alternative accounts and relative temporal expressions:** An alternative year and `three years later` were erased by overly local event ownership; **three regressions** occurred in a development batch. The source-level disagreement/temporal uncertainty guard prevents their emission.
3. **Passive actor swaps and competing dates:** seven regressions in a subsequent development batch were fixed by ordering passive roles and auditing opaque same-role date evidence.
4. **Coordination, year projection and pronominal negation:** The final batch exposed a trailing-date error (`X built Y and Z built W in YEAR`), a pronoun denial (`it was not repaired by X`), and year-only output shape mismatch. The final version refuses unresolved coordinated date inheritance, considers same-actor pronominal denial, and projects a source-anchored year for year-only queries.

**Do not reuse earlier development batch summaries as final results.** Only final-hash `runs_v59/regression_*.json` files enumerated by `verify_v59.py` belong to the accepted inherited replay. The corrected implementation is still a research candidate: failure absence in a bounded suite is not proof of arbitrary-input safety.

## 6. Encryption, reproducibility, and integrity

Per-decision rows were canonicalized and sealed with the recovered native `RHEACryptoMethod` using version-, mode- and index-bound authenticated context. Raw rows, encrypted records and aggregate summaries are preserved. Keys are **32-byte secrets stored separately from the distributable ZIP**. Tampered ciphertext and wrong authentication contexts were both rejected. For the final runs:

| Verification | Result |
|:---|---:|
| v0.58 authenticated decision receipts | **4,672/4,672** |
| v0.59 authenticated decision receipts | **4,645/4,645** |
| Total verified decisions across both research builds | **9,317** |
| Wrong-context/ciphertext-tamper rejection | **4/4** |
| v0.59 inherited output coverage | **4,518 unique case indexes** |
| Uniform final v0.59 code SHA across batches | **Yes** |
| Original v0.56/v0.57/repositories changed | **No** |

The receipt verification script *reads* the separate keys at runtime; it does not display them. Integrity of an encrypted receipt proves that an output has not changed under its key/context; it does **not** prove that the output is semantically true.

### Reproduction (existing full parent research kit required)

Place `v58/` and `v59/` beside the unchanged `v55/`, `v56/` and `v57/` folders recovered from the original frozen research archives. The recovered parent code is resolved by `audit_v56.A.main()` into a temporary runtime; the parent ZIP SHA above should be checked before use. The separate keys should remain outside the shared archive.

```shell
python -B v59/verify_v59.py
python -B v59/evaluate_v59.py --mode controlled
python -B v59/evaluate_v59.py --mode regression --start 0 --stop 1000
python -B v59/evaluate_v59.py --mode regression --start 1000 --stop 2200
python -B v59/evaluate_v59.py --mode regression --start 2200 --stop 2800
python -B v59/evaluate_v59.py --mode regression --start 2800 --stop 3400
python -B v59/evaluate_v59.py --mode regression --start 3400 --stop 4518
```

The new 25-case holdout has already been scored once; **further repetitions must be labeled replay, not a first independent test**. Reusing it to tune algorithms would make any future gain post-holdout development evidence.

## 7. What is established and what is not

**Newly demonstrated:** nontrivial source-bound temporal propositions, cross-voice role guards, some inflectional and modifier alignment, strict PMR admission, source/citation anchors, reproducible all-case regression preservation, encrypted audit, and small improvements on human-written replay examples.

**Not demonstrated:** general semantic induction across unfamiliar authors, unknown vocabulary/relations, unresolved coreference, compositional synonyms, nested quotation, arbitrary factual question answering, generative language response, robust contradictionary truth maintenance across distributed memory, general RHEA-QCI dynamical semantics, quantum computation, or performance relative to commercial transformer models.

**Next experimental architecture:** a native multi-layer **referent and proposition identity lattice**, with separately learned lexical/morphological roles, source-authored proposition decomposition, explicit scope/quote operators, referential continuity, reversible ambiguity states, recursive contradiction-aware PMR retractions, and *fresh* heterogeneous human-authored tests. It must track provable role transformations rather than rely on question-conditioned text proximity. The next independent holdout should be drawn from a distinct human-authored corpus, not re-scored SQuAD contexts.

## Conclusion

**Partial implementation achieved; the central generalization objective remains open.** The honest result is a safe and auditable native RHEA-QCI temporal meaning-construction research adapter, not a substitute for a general semantic model. No threshold relaxation or pretrained parser was introduced to mask the deficiency. v0.56 remains the selected baseline, v0.55 remains frozen, and v0.58/v0.59 remain experimental until independently measured generalization improves.
