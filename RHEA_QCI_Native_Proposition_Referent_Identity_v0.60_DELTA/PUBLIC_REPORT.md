# RHEA-QCI: Public Research Progress Report

**Native evidence-grounded semantic computation, referent identity, and PMR authority**  
**Zadien Labs | Research status through v0.60 | 12 December 2026**  
**Status: Experimental research. Not a production general-purpose language model.**

> **Principal finding.** RHEA-QCI has a functioning, evidence-conditioned output pathway and a progressively more capable native semantic representation stack. The latest v0.60 implementation improves source-grounded decisions on controlled transformations while preserving the complete inherited evaluation. It **does not yet generalize reliably to independently selected unfamiliar human prose**: the reserved v0.60 test remained at **1 correct answer out of 25 answerable questions**, with **12/12 mechanically constructed actor-swap negatives rejected**. That limitation is the central research result, not a footnote.

## 1. Executive summary

RHEA-QCI is an experimental effort within the RHEA-UCM research program to perform factual interpretation and decision-making with native symbolic, relational, contextual, and authority-constrained computation. The tested implementation does **not** rely on a transformer, pretrained language model, pretrained embedding model, or external semantic parser to make its temporal QA decisions. It also does not synthesize open-ended conversational prose. Given source text and a question, the prototype may construct a dated proposition, route a source-bound proof through an existing native PMR authority gate, and emit the exact source date with its citation index—or abstain.

The 2026 development sequence moved from contextual ownership and semantic identity through relational induction, clause/event decomposition, typed authority states, native event graphs, and ultimately a bounded proposition-and-referent identity lattice. The key engineering shift is treating a missing representation as different from a disproven representation. More evidence investigation can occur without turning unsupported claims into answers.

In v0.60, three methods were evaluated: explicit naming/alias continuity, nominalized event identity (for example, *restore* and *restoration* with explicit participants), and overt relative-clause binding (*the bridge, which was restored...*). A dangerous first implementation misread when events were **announced, funded, discussed, or cancelled** as when they occurred. That rule was rejected, and the retained version requires an explicit occurrence/completion assertion for new nominal proofs.

The final v0.60 replay preserved **3,539 previously correct decisions on 4,518 inherited cases**, introduced **zero newly unsupported answers**, and improved controlled development cases from **123/166 to 161/166**. It recovered **one** answer on a previously exposed 14-question human-written development set, but **none** on the separately frozen 25-question human-written holdout. This research therefore supports *bounded, auditable semantic construction*, not a claim of broad natural-language understanding or superiority to current LLMs.

## 2. Research goals and claim boundaries

The architectural objective is to construct source-grounded meaning rather than simply match words. For a question such as “When did the Aster Society restore the vault?”, an admissible answer must have evidence of the **actor**, the **action**, the **patient**, and the **event-owned date**. Replacing the actor with an unsupported organization must not preserve the answer. A reported plan, denial, quotation, unrelated date, or later correction must not silently become an affirmative fact.

These goals are intentionally stricter than ordinary passage extraction. Yet the experiments so far assess a restricted class of mostly temporal, extractive questions. They **do not establish** general intelligence, broad language comprehension, creative language generation, physical/quantum computational advantage, or validation of every equation claimed elsewhere in the full RHEA-UCM research corpus. The names RHEA-UCM and QCI identify the research architecture; their use here is **not evidence of quantum hardware execution** or a complexity-theoretic result.

## 3. Architectural progression

The following milestones describe the recovered implementation hierarchy. Version labels indicate research builds and development artifacts, not independently certified capabilities.

| Period | Research layers | Architectural contribution | Status of evidence |
|---|---|---|---|
| v0.38–v0.44 | Native Semantic Identity; Referential Hypothesis Regulation; Contextual Segmentation; Semantic Dependency/Discovery/Abstraction/Induction | Introduced identity, context, and recursive semantic primitives | Historical source hierarchy recovered; not rebenchmarked comprehensively for this report |
| v0.45–v0.50 | Polyphasic hypotheses, semantic investigation/transformation, compositional clause compilation, contextual evidence, relational induction | Separated candidate propositions from admission and context ownership | Prior experiments archived; this release does not rerun every earlier subsystem |
| v0.51–v0.55 | Clause anchoring, operator induction, semantic normalization, temporal alignment, clause-local event ownership | More precise event/role/date ownership; v0.55 frozen research baseline | v0.55 inherited preservation previously reported at 3,954/3,954; not a claim all outputs were correct |
| v0.56 | Native Recursive Atomic Event Formation | Typed coordination, qualifier handling, output safeguards, unchanged PMR gate | Selected research baseline; 4,518-case archive |
| v0.57 | Native Authority-State Differentiation | Explicit no-representation, ambiguity, contradiction, proof-ready and output-revoked states | Session-level output revocation; not persistent in-place PMR root revocation |
| v0.58–v0.59 | Native Meaning Graph / Compositional Role-Span Constructor | Source-bound graph and constrained active/passive temporal reconstruction | 4,518-case inherited replay; limited independent natural-prose transfer |
| **v0.60** | **Native Recursive Proposition and Referent Identity** | Explicit alias lattice, nominalized event identity, local relative antecedents | **4,518-case preserved replay; 166-case development evaluation; separate 37-case holdout** |

RHEA's *output pathway* is real: it returns a date and a source index after authority admission. It is **not** merely an ingestion pipeline. But its present output channel is extractive and non-conversational. That distinction is critical to interpreting the results.

## 4. Current technical architecture

The v0.60 test path is:

**Source ingestion → recursive context and ownership → native event/proposition construction → referent-identity hypotheses → contradiction/ambiguity checks → PMR authority gate → cited answer or abstention.**

A candidate proposition is represented as

\[
p=(a, r, o, t, \pi, \omega, i, [u,v), \rho),
\]

where \(a\) is actor, \(r\) predicate, \(o\) patient, \(t\) a source-owned temporal value, \(\pi\) polarity, \(\omega\) contextual owner, \(i\) source index, \([u,v)\) the original source span, and \(\rho\) provenance. These fields are represented explicitly or carried through parent RHEA context and proof records; not every field is in a single v0.60 Python dataclass.

The referent structure uses nodes for mentions and **source-authored explicit identity edges**, for example an acronym in parentheses or an overt *also called* construction. A shared spelling alone is not enough to merge two actors. Contested alias assignments remain unresolved. The **nominalization** layer relates only licensed morphological forms and explicit role-bearing phrases; it does not guess that arbitrary synonyms denote the same event. The **local relative** layer may bind an overt *which was restored in 1946* to an immediately adjacent matching noun phrase, but does not perform unrestricted pronoun resolution.

For a question \(q\) and context \(C\), denote the admissible source-supported candidate set by

\[
D(q,C)=\{p\mid \text{literal roles, licensed identity and morphology, source date, scope and polarity agree}\}.
\]

An extractive answer is permitted only when the eligible values are unambiguous and the unchanged native authority gate admits the corresponding source proof:

\[
\text{emit}(q,C)=
\begin{cases}
(t,i), & |\{t(p):p\in D(q,C)\}|=1\ \land\ \mathrm{PMR}(\mathrm{proof})=\mathrm{admit},\\
\bot, & \text{otherwise.}
\end{cases}
\]

Here \(\bot\) means *abstain*. The equations summarize the **implemented, bounded Boolean proof conditions**. They are not offered as newly validated equations of the full 44-equation RHEA-UCM corpus, nor as proof of quantum computation. A nonempty multi-hypothesis candidate set can carry the diagnostic ambiguity \(H=\log_2|D|\), but no general continuous semantic field was validated in this study.

**Authority is not a language-likelihood score.** The PMR gate was not weakened to obtain more answers. New candidates must retain literal evidence spans and a compatible native root trace. The previous v0.57 ledger's output revocation also does not constitute durable PMR root deletion across arbitrary distributed sessions.

## 5. Benchmark design and result provenance

Four distinct evaluations were used. Their denominators and exposure status must not be combined casually.

| Dataset / purpose | Status | Parent v0.59 | v0.60 | Important qualification |
|---|---|---:|---:|---|
| **Inherited regression** | 4,518 archived cases re-executed | 3,539/4,518 | **3,539/4,518** | 0 changes, 0 lost correct decisions, 0 newly unsupported answers |
| **Controlled semantic development** | 166 investigator-authored cases | 123/166 | **161/166** | +38; designed cases, not unseen natural language |
| **Previously exposed SQuAD questions** | 14 human positives + 11 constructed negatives | 11/25 | **12/25** | Positive recovery 0/14 → 1/14; post-exposure development result |
| **Frozen v0.60 holdout** | 25 human positives + 12 constructed negatives | 13/37 | **13/37** | Human positives **1/25 → 1/25**; negatives **12/12 → 12/12** |

The frozen v0.60 holdout was selected by a pre-execution SHA-256 ordering rule, screened for source/context overlap against explicitly referenced older corpora, and stored with a manifest before the v0.60 constructor was executed. It was scored after code selection and completion of the inherited regression, and was **not used for subsequent tuning**. However, it is still drawn from the same archived SQuAD family as earlier experiments, so it is a **within-corpus reserved sample**, not a wholly independent new corpus. The actor swaps are **mechanically constructed**, not independently human-authored unanswerable questions.

On the inherited questions, the source archive has 2,232 answerable cases and 2,286 unsupported cases. The unchanged v0.59/v0.60 output is correct with citation on **1,253/2,232 answerable cases (56.1%)** and abstains on **2,286/2,286 unsupported cases in this particular audit**. **Two emitted answers on the answerable subset remain incorrect**; neither v0.60 nor the high negative abstention count repairs them. Total exact decisions are **3,539/4,518 (78.3%)**. That single aggregate is not a measure of comprehensive semantic competence.

### Development ablation

To separate algorithmic contributions, the same 166 controlled cases were run with different portions of the v0.60 constructor enabled:

| Configuration | Correct decisions / 166 |
|---|---:|
| Inherited v0.59 pathway | 123 |
| Nominal propositions, no alias links | 145 |
| Nominal propositions + explicit aliases | 157 |
| Local relative clauses alone | 127 |
| **Selected combination of all three** | **161** |

The variants were run on development cases, **not** treated as five independent datasets. Their mean timings are order-dependent within one process; they are diagnostic, not speed rankings.

## 6. Defects discovered and how the design changed

The v0.60 research effort identified a source-semantics failure that superficially looked like an accuracy improvement: if a sentence said an organization's restoration **was announced in 1946**, the first constructor could answer a question asking when the organization **restored** the object. An announcement date is not necessarily the event date. Related errors occurred for funding, discussion and cancellation. In the first 152-case development comparison the experimental rule introduced **20 new unsupported outputs**. That version was **rejected**.

The retained version uses a stricter occurrence/completion requirement (*occurred*, *took place*, *was completed*, etc.) and blocks unsupported event-state transfers. After the correction, the 152-case development suite improved to 147/152 with **no new unsupported outputs** and no lost previously correct decisions. A second, local relative-clause method was then added and contrastively checked. On the expanded 166-case suite, the selected configuration achieved 161/166. The five remaining controlled failures were **inherited parent outputs**, not new v0.60 positives.

Another early issue caused the relative-clause constructor to veto its own source-backed proof because its enclosing sentence had been labeled opaque by the older parser. The correction recognizes the explicit relative proof span without treating it as an independent competing clause; other conflicting or ambiguous evidence remains subject to veto. This recovered one previously exposed human-written case asking when a specific suspension was lifted. That result is a real development observation, but **not independent generalization**.

**Unresolved mechanisms** remain important: cross-sentence pronouns, synonym/paraphrase entailment, event nominalizations without overt occurrence markers, open coordination, changes of source speaker/owner, relative temporal arithmetic, embedded reported facts, and true cross-session PMR root revocation. At present these frequently lead to abstention.

## 7. Runtime, reproducibility and cryptographic audit

All v0.60 measurements in this report were executed with **Python 3.13.5, PyTorch 2.10.0+cpu on Linux**. CUDA was unavailable; no dedicated AVX2 kernel was benchmarked. The complete inherited pipeline, including parent reconstruction/authority layers and the added v0.60 adapter, measured **13.55 ms mean**, **7.52 ms median**, **39.89 ms p95**, and **85.87 ms p99** across the 4,518 final replay cases. Peak process RSS across batches was approximately **1,069 MiB**, including parent native machinery and evaluation context. The previous v0.59 timings were collected in separate runs and are **not a controlled speed superiority comparison**. No result on the developer's local NVIDIA GPU is claimed.

The v0.60 audit produced and independently decrypted **4,746 version/context-bound encrypted decision receipts**: 4,518 inherited, 166 controlled, 25 previously exposed, and 37 frozen-holdout cases. The verifier also rejected three deliberate authentication failures: modified ciphertext, wrong context, and wrong purpose. Earlier v0.58/v0.59 archives contain **9,317 authenticated receipts** that were separately reverified during this continuation. Receipt authentication supports *record integrity*—it does not prove that benchmark labels, source interpretations, or the underlying scientific theory are correct. The raw JSON decision files remain plaintext, and receipt keys are delivered **separately** from distributable research archives.

Frozen source identifiers:

- Parent v0.56 archive SHA-256: `c7ad9415b64d2c7d730d4b7dc95750f91a9dd8891c6888a6883eca429611e227`
- v0.59 semantic constructor SHA-256: `7beb18e149159971fc12801c762f258b5f41f737c58cad41cb08c74b42c71f42`
- **v0.60 referent/proposition constructor SHA-256:** `b332f7fc3e1cbee423bacf29cd22bafa160814c022569d9b30a9d95a77c79153`
- **v0.60 adapter SHA-256:** `5ee26f2edf473fba14823210c4f13aa95ee39924f04fea8c97041de6a927a6b6`
- Reserved v0.60 holdout SHA-256: `fc9933fc8c006df8789784340337f72e8b87d1dd607f1a11544d206560744159`

No upstream GitHub repository was modified in this work. Parent archives and archived receipts were left unchanged. The v0.60 implementation is a **research delta**, requiring the recovered prior hierarchy for re-execution; it is not a standalone product.

## 8. What the public should and should not infer

**Supported by measured evidence:** an authenticated, source-cited, date-extractive response path; strict role/date/context ownership on the tested cases; preservation of the inherited 4,518-case decision set; controlled gains for explicit alias and nominal/relative constructions; authenticated audit records; and conservative abstention on the new actor-swap controls.

**Not established:** general understanding of unfamiliar human prose; broad novel referential continuity; natural-language conversation or generative planning; zero error outside the tested negatives; state-of-the-art transformer competitiveness; speed or efficiency advantage; general learning from arbitrary input; production-grade secure deployment; comprehensive validation of RHEA-UCM's complete mathematical corpus; quantum computation; or a proof that conventional computation equals quantum computation.

The public report does not blend **previously reported** results, **newly executed** results, and **untested** hypotheses. It also does not compare the separate historical transformer results against the current v0.60 suite as though those systems had run an identical benchmark. No such matched current experiment was executed.

## 9. Next research steps and promotion conditions

**Proposed v0.61 target: Native Recursive Referential Hypothesis Reconciliation.** The goal is to preserve competing entity/event identities across paragraph boundaries and collapse them only when an admissible evidence path supports the merge. Explicitly licensed paraphrase relations, deictic corrections, and nested scope must be modeled without reusing one event's date as another's. A proof should also be able to be withdrawn or superseded across persistent PMR sessions, not just withheld at the output boundary.

A release-quality evaluation should use (1) **new external human-authored corpora**, not just additional SQuAD excerpts, (2) independently written answerable and unanswerable questions, (3) unseen paraphrases and changed actors/roles, (4) quoted and conflicting contexts, (5) exact source-support/citation adjudication and calibrated abstention, (6) full inherited regression, and (7) reproducible latency, memory and security measurements. Constructed negatives are useful adversarial controls but cannot replace genuine human-authored unsupported questions.

The principal promotion test is not whether a handcrafted phrase works. It is whether the same **unchanged constructor** transfers to unfamiliar authors and question forms **without increasing unsupported answers or breaking PMR authority**. A materially improved independent positive-answer rate and stable safety results are required before claiming that RHEA-QCI constructs generally usable meaning.

## 10. Conclusion

The development program has made real, inspectable progress: output exists, semantic errors have been localized, several native representation classes are implemented, and extensive regression and encrypted audit evidence survives across versions. v0.60 demonstrates that **explicit referent identity and nominal/relative proposition construction can be added without changing previous decisions** in the measured inherited suite.

The most important scientific outcome is equally clear: **the present implementation is still a constrained temporal proof constructor, not a general replacement for large language models**. On the newly reserved human-authored temporal set, it made no additional correct answers. That limits the present claim and identifies the next architectural work. The objective is measurable semantic generalization under integrity constraints—not merely a larger set of source patterns.

## Methodological notes and attribution

The retained archive and source hashes enable byte-level traceability. To reproduce the current experiment, reconstruct the original v0.56 parent hierarchy and prior v0.57–v0.59 deltas, place the separate 32-byte v0.60 receipt key outside the public archive, and execute `v60/verify_v60.py` through the recovered `audit_v56` bootstrap. `v60/evaluate_v60.py` provides bounded replays; a new run of the already-scored holdout would be **a replay**, not a new independent test. The research package includes the frozen fixture and the first-scoring results with version-bound encrypted receipts.

The human-written questions and Wikipedia passage excerpts used in the temporal evaluations were sampled from the **Stanford Question Answering Dataset (SQuAD)**, created by Pranav Rajpurkar, Jian Zhang, Konstantin Lopyrev and Percy Liang. SQuAD is distributed under **CC BY-SA 4.0**; official information is at `https://rajpurkar.github.io/SQuAD-explorer/` and the 2016 publication is Rajpurkar et al., *SQuAD: 100,000+ Questions for Machine Comprehension of Text*, EMNLP 2016 (DOI `10.18653/v1/D16-1264`). The mechanically constructed negatives and synthetic development examples are Zadien Labs research fixtures, not SQuAD crowdworker questions.

**Public status at release:** v0.55 frozen; v0.56 selected research baseline; v0.57–v0.60 experimental. No repository changes. No production release or validated general-semantic breakthrough is claimed.
