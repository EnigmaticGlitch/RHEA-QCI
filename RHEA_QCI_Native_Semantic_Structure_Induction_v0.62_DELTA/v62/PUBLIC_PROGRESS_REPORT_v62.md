# RHEA-QCI: Public Research Progress Report

**Native Semantic Structure Induction and Decision Integrity**  
**Zadien Labs | Paul M. Roe research program | December 13, 2026**

**Status: experimental research; v0.62 candidate not promoted.**

## The research result

RHEA-QCI has a working native, evidence-conditioned question-answering and Level 0 response pathway. This increment demonstrates bounded supervised learning of reusable semantic layouts, with native PMR admission, authenticated model versioning, explicit rollback and a functioning controller. It also demonstrates where the current architecture fails: the new layouts did not improve a frozen unfamiliar-prose evaluation and a broad correction reviewer incorrectly withheld one previously correct answer. The earlier checkpoints remain intact.

The goal remains an all-native RHEA architecture capable of competing with and eventually replacing language models. This is a research direction, not an achieved performance or deployment claim. No pretrained transformer, external semantic parser or embedding model is used by the tested inference runtime. Assistant-authored training annotations and research code are disclosed; autonomous grammar discovery from unrestricted prose has not been demonstrated.

## Progress across versions

| Research version | Demonstrated milestone / result | Evidence boundary |
|---|---|---|
| v0.38–v0.44 | Identity, context and recursive semantic induction. v0.44 learns a single shared anchor and answer placeholder. | Archived source hierarchy, not independently rerun in full |
| v0.45–v0.50 | Polyphasic hypotheses, contextual visibility, learned operator transitions, typed query fields. | Existing native representations and PMR admission |
| v0.51–v0.55 | Clause anchoring, operators, normalization, temporal alignment, local event ownership. | v0.55 frozen; previously reported 3,954/3,954 inherited outcomes preserved |
| v0.56 | Atomic event formation and output safeguards; 83/85 new controlled cited answers; 42/42 adversarial decisions. | Selected research baseline; only 1/40 fresh human answers at this stage |
| v0.57 | Typed authority states and session output revocation. | Not durable PMR root revocation |
| v0.58–v0.59 | Native event graphs, role spans and compositional reconstruction; 3,539/4,518 inherited decisions correct by v0.59. | Limited transfer to unfamiliar natural prose |
| v0.60 | Explicit alias lattice, nominal events and local relative clauses; controlled 123/166 to 161/166. | Reserved same-corpus questions: 1/25 answerable correct |
| v0.61 | Adjacent referent binding, local predicate definitions, five controller actions. Controlled 120/138 to 138/138. | Exact inherited replay retained; no additional natural-prose gain |
| v0.62 | Learned multi-role source and question layouts; native model admission and explicit rollback; new output review. | Constructed controls 264/264; adversarial audit 42/43; frozen novel-prose accuracy unchanged and one inherited regression |

Earlier figures are historical benchmark evidence. The v0.62 evaluation is the new experiment reported here; no previous corpus is presented as new independent validation.

## What the system learns

The training process uses 66 explicitly labelled, constructed source/question pairs and 111 negative contrasts. It derives 22 typed layouts that preserve actor, predicate, patient and date slots. Each admitted layout is supported by distinct examples, commits to their provenance, and passes the existing native RHEA-PMR authority procedure. Inference composes learned source and question layouts through role identity. It preserves source spans, considers competing bindings and requires a complete match for new candidate formation. A date remains linked to its event rather than merely appearing in the same text.

Exact form memory, untyped participant matching, complete typed layouts and partial matching were compared. Untyped matching added 15 unsupported outputs on the expanded controls even though it used the same native PMR gate. Complete typed matching recovered all desired controlled answers and produced stronger representation accuracy in the separate adversarial audit than partial matching. PMR admits structural support supplied by the compiler; it cannot repair an incorrectly grounded semantic proposition by itself. The canonical native dynamics and trust floor were unchanged.

The new output review also identified unsafe inherited answers after later corrections, competing dates, nonassertive source text and unfamiliar qualifications. An overbroad review is harmful in a different way: it can reject a valid fact because the same date appears in a correction about another entity.

## Measured results: final frozen candidate

| Evaluation | Parent v0.61 | Candidate v0.62 | Unsupported emissions, parent to candidate |
|---|---:|---:|---:|
| Constructed development | 261/264 | 264/264 | 0 to 0 |
| Adversarial development audit | 27/43 | 42/43 | 15 to 0 |
| Main inherited regression | 3,539/4,518 | 3,538/4,518 | 0 to 0 |
| Reused supplemental controls and prose | 432/478 | 432/478 | 6 to 6 |
| Frozen external prose evaluation | 24/48 | 24/48 | 1 to 1 |
| All final recorded decisions | 4,283/5,351 | 4,300/5,351 | 22 to 7 |

The aggregate mixes controlled, reused and prospective cases; it is not a single independent accuracy estimate. There are 18 new correct decisions and one lost correct decision. No newly wrong emission was introduced, but seven unsupported emissions and three wrong positive emissions remain inherited across the final datasets. On the main regression, 4,517/4,518 answers and citations match the parent; the missing correct answer blocks promotion.

## Fresh human-authored prose: decisive limitation

A separate research track froze eight federal agency source pages before fitting. It selected complete human-authored sentences, sometimes from nonadjacent paragraphs, and prepared 24 assistant-authored supported questions and 24 constructed unsupported contrasts. The source agencies are NARA, NASA, NOAA, NPS and USGS; this is separate from the earlier Wikipedia/SQuAD datasets. An exact normalized text and URL comparison of 53,310 historical strings found no exact overlap. This is corpus-disjoint at that level, not proof of comprehensive semantic independence. The fixture and model were frozen before testing; the candidate was not tuned on the results.

The supported question count remained **1/24 (4.17%)**, and unsupported questions were correctly rejected **23/24 (95.83%)**. Both versions produce the same one inherited wrong answer after an explicit passage-wide date withdrawal. The new representation compiler forms no admissible candidate in this set. Its 24 answerable cases yield 21 `AUTHORITY_UNRESOLVED` and three `NO_REPRESENTATION` diagnostics, indicating that coarse context guards and missing structures remain central constraints. Removing the guards without local semantic ownership is not a justified remedy.

## Control, learning and integrity

A separate 23-rule test model acquired a new labelled layout through the original native PMR gate. An encrypted version journal permitted explicit rollback, rejected an unrequested rollback and restored the previous model bytes. The 23-rule test model did not replace the frozen 22-rule test candidate. Five live controller session checks passed: answer, correction revocation, rejected replay of revoked proof, disambiguation and request for evidence. Twenty model/integrity/controller checks passed. This is a bounded local controller with an actual response interface, not a general autonomous controller or generative conversational system.

The inherited runtime remains unchanged. The prior v0.61 receipts (4,723) authenticated again. The current archive contains 10,435 newly verified decision receipts, of which 5,351 belong to the final evaluation and 5,084 to developmental/repeated runs; four authenticated model files represent three distinct model identities. One additional authenticated integrity/controller result bundle is included. The receipt key is separate. These checks establish record integrity under the tested keys and associated context, not semantic truth or comprehensive production security.

CUDA and Torch were unavailable; the host reports NumPy AVX2 capability, and the actual symbolic/PMR path uses scalar CPU computation. The inherited replay averaged 42.07 ms for the parent and 44.80 ms for the candidate, approximately 6.5% incremental mean overhead, with candidate peak process RSS 891 MiB. These were shared-workspace measurements, not controlled speed/cost comparisons against LLMs. No GPU, neural simulation, quantum speedup or proof of general intelligence is claimed.

## Decision and research direction

**Do not promote the complete v0.62 candidate.** Preserve it and its authenticated evidence while keeping the prior checkpoints. The next research target is v0.63, Native Recursive Claim-Local Authority and Semantic Dependency Formation. The architecture needs typed correction targets, separate temporal attachments for independent and dependent events, clause-local polarity and attribution, and persistent semantic dependencies. It must investigate missing meaning without using broad lexical cues as authority. A correction about Maple Hall cannot revoke Cedar Hall simply because the date is shared; a passage-wide correction must revoke the affected claims even when the parser lacks a newly learned layout. These named problems are the basis for new controlled cases and a new corpus frozen before fitting. The v0.62 corpus is now exposed and must be treated as development material in future work.

The long-term goal cannot be measured by brain-simulation scale, number of rules, or receipt volume alone. It requires reliable transfer to new language, effective acquisition and revision of relational knowledge, accurate controller outputs, and a matched comparison against strong contemporary language-model baselines. The present research establishes specific bounded computational capacities and their limits. It leaves unfamiliar-prose comprehension and broad LLM competitiveness unresolved.

**Evidence:** v0.60 public report (December 12, 2026); v0.61 technical report and public update; v0.62 technical report, frozen fixture/model manifests, raw decision files, verified receipts and architecture audit. Full source URLs and annotation provenance appear in the new research kit. No upstream repository changes or public posting were performed.
