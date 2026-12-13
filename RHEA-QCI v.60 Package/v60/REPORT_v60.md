# RHEA-QCI v0.60 | Technical Research Delta

**Target:** Native Recursive Proposition and Referent Identity  
**Status:** Experimental; frozen 2026-12-12  
**Provenance:** Zadien Labs RHEA-QCI; inherited v0.56 selected research baseline with v0.57-v0.59 delta hierarchy. No upstream GitHub changes.

## Summary

This increment adds bounded semantic identity to the v0.59 extractive QA architecture. It only attempts to construct a new proposition if v0.59 has abstained and the typed v0.58/v0.59 state is suitable for *continued representation search*. All newly constructed propositions retain exact source spans and must pass the **existing native PMR gate**. It is not a conversational response generator, synonym resolver, large language model, or evidence of quantum computation.

The independent finding is limited: on the reserved within-corpus human-authored SQuAD temporal holdout, v0.59 and v0.60 both scored **1/25 answerable** questions; both rejected **12/12 mechanically generated actor-swap negatives**. The 38/166-case controlled-development gain does not transfer to the reserved 25 human questions.

## Implementation

- `referent_proposition_v60.py`: evidence-bound construction and identity graph.
- `probe_v60.py`: read-only v0.59 wrapper; checks native authority classification and preserves inherited output unless eligible to investigate further.
- `IdentityLattice`: explicit parenthetical acronym and overt *also called/also known as* edges; retains per-edge source, span, and source SHA; ambiguous shorthand shared by unrelated named entities remains contested; paths capped at four edges.
- `parse_nominals`: query-independent extraction of event noun, actor, patient, and owned date; a nominal expression only denotes an occurring/completed event when the source expressly states occurrence or completion. Proposals, cancellations, funding, announcements and other event-adjacent statements are not event witnesses.
- `parse_relatives`: local overt *which was/were [verb] in/on/during [date]* binding, requiring a literal adjacent patient and verb morphology. No general anaphora or distributed discourse resolution.
- `compile_propositions`: uses bounded source/claim ownership, typed provenance, polarity/ambiguity checks and same-value evidence consensus. Disagreement or competing opaque clauses leads to abstention, not probability-based promotion.
- `from_selected`: checks `can_enter`, preserves previous answers and routes admissible dated proof through the parent `semantic_investigation.core.gate` with source-span equality assertion. Output after gate must agree with the proposed date and citation. `probe_v60` separately requires `State.PROOF_READY` for new output.

**Important caveat:** The represented event is intentionally a tightly bounded temporal proposition. Explicit identity edges and nominal morphology do not imply open-domain semantic equivalence.

## Experimental sequence and rejections

The first nominal form allowed the date of *an announcement of restoration* to answer *when restoration occurred*. That earlier version introduced **20 new unsupported outputs** on a 152-case development suite. It was rejected. The source grammar was tightened to require explicit event occurrence/completion, and the same 152 controlled cases improved to 147/152 with no new unsupported answers. The final development set was expanded to 166 with contrastive relative-clause and scope cases; the final selected method scored **161/166**, whereas frozen v0.59 scored 123/166. The five remaining wrong decisions were inherited errors; no new positive error was introduced on this controlled fixture.

A second candidate incorrectly treated a relative event's enclosing unparsed sentence as an independent opaque competitor. The retained code isolates the exact relative proof span and still blocks rival clauses with conflicting evidence; no broader clause-isolation bypass was added.

## Benchmark and exact denominators

| Category | Cases | Parent correct | v0.60 correct | Changes | New unsupported |
|---|---:|---:|---:|---:|---:|
| Inherited archive (same code hash) | 4,518 | 3,539 | 3,539 | 0 | 0 |
| Controlled development (synthetic) | 166 | 123 | 161 | +38 | 0 |
| Previously exposed SQuAD positive + swap negative | 25 (14+11) | 11 | 12 | +1 | 0 |
| Frozen SQuAD positive + swap negative | 37 (25+12) | 13 | 13 | 0 | 0 |

**Inherited decomposition:** 2,232 answerable and 2,286 unsupported cases. The inherited system returns correct cited answers for 1,253/2,232 and abstains for 2,286/2,286 unsupported. Two incorrect positive answers remain inherited, and 977 answerable cases are not correctly answered. Thus 3,539/4,518 is an exact decision score, not a claim of complete semantic ability.

**Method ablation on the 166-case development fixture:** frozen inherited 123; nominal-only 145; nominal+explicit-alias 157; relative-only 127; selected combined 161. This ablation is *development-data selection*, not independent validation.

**Holdout design:** a SHA-256-ordered deterministic selection from a previously archived SQuAD pool, with explicit older-corpus identifiers excluded. The fixture/manifest were frozen and hashed before v0.60 inference, then scored once after the inherited replay was approved. Because prior work used SQuAD, this remains a **within-corpus reserved sample**, not an independent external dataset. Mechanically constructed actor swaps are not representative of all naturally unsupported questions. Do not tune a new variant against this now-exposed fixture and call it unseen.

## Runtime and security

The benchmark execution used Linux, Python 3.13.5, `torch 2.10.0+cpu`; CUDA was unavailable and no AVX2-specific kernel was tested. The inherited 4,518-case replay reports mean 13.55 ms, median 7.52 ms, p95 39.89 ms, p99 85.87 ms, peak RSS about 1,069 MiB. This includes prior modules, not only the v0.60 adapter, and is not a matched comparison against v0.59 runtime.

`evaluate_v60.py` produced **4,746 encrypted individual decision receipts** in seven verified batches (4,518+166+25+37). `verify_v60.py` independently canonicalized and decrypted each receipt with `RHEACryptoMethod`, verified batch source/adapter hashes and holdout freeze hash, and rejected ciphertext tampering, wrong associated context, and wrong purpose. Results are in `verification_v60.json`. Earlier v0.58/v0.59 receipts (9,317 combined) were separately reverified, not regenerated. Authenticated receipts prove record integrity, not scientific truth or hidden benchmark ground truth correctness. Raw decision `.json` files are intentionally transparent plaintext for reproducibility; distribute the 32-byte receipt key **separately**, outside the public delta ZIP.

## SHA-256 freeze identifiers

- v0.56 parent archive: `c7ad9415b64d2c7d730d4b7dc95750f91a9dd8891c6888a6883eca429611e227`
- v0.59 semantic source: `7beb18e149159971fc12801c762f258b5f41f737c58cad41cb08c74b42c71f42`
- v0.60 semantic source: `b332f7fc3e1cbee423bacf29cd22bafa160814c022569d9b30a9d95a77c79153`
- v0.60 adapter source: `5ee26f2edf473fba14823210c4f13aa95ee39924f04fea8c97041de6a927a6b6`
- frozen reserved holdout: `fc9933fc8c006df8789784340337f72e8b87d1dd607f1a11544d206560744159`

## Reproduction

1. Restore the original v0.56 research archive, plus the v0.57, v0.58, and v0.59 research deltas, preserving their module-relative directory hierarchy. The v0.60 archive is deliberately not a replacement for those ancestors.
2. Unzip this delta into the same `session/` parent, yielding `session/v60/`. **Do not change** either frozen source file or the reserved holdout.
3. Place the 32-byte receipt key as `session/RHEA_v60_Receipt_Key.bin` with restrictive permissions. Do not include it in a publicly downloadable source archive. The verifier does not generate a new key.
4. From the reconstructed environment, run `python v60/verify_v60.py`. The runner bootstraps the parent environment through `audit_v56` and verifies existing results **without re-scoring the holdout**. Compare output to `v60/verification_v60.json`; `verified_at_utc` reflects verification time, not a benchmark value.
5. For authorized repeated experimental runs, use `python v60/evaluate_v60.py --mode regression --start 0 --stop 1200` and the other four replay boundaries documented in the code. Such a rerun is an *audit replay*, not an independent holdout. Avoid replacing the original receipt files or key unless intentionally creating a new version with new provenance.

Some previous implementation dependencies are archived in parent ZIPs and may need their original import paths reconstructed. The current delta is not independently runnable without the parent hierarchy.

## Public research next target

**v0.61 — Native Recursive Referential Hypothesis Reconciliation:** typed competing referents across source and question boundaries, source-licensed paraphrase inference only, correction/speaker scope tracking, and durable PMR authority revocation beyond a session-local output veto. Freeze a genuinely external human-written evaluation set before hypothesis tuning; measure correct supported answer rate, unsupported answer rate, exact citation support, abstention, runtime, memory and cryptographic integrity. Promote only after a new untouched heldout test demonstrates positive transfer with no unacceptable safety regression.

## Source-data attribution

SQuAD (Stanford Question Answering Dataset) by Pranav Rajpurkar, Jian Zhang, Konstantin Lopyrev, and Percy Liang, EMNLP 2016, *SQuAD: 100,000+ Questions for Machine Comprehension of Text* (DOI 10.18653/v1/D16-1264), distributed under **CC BY-SA 4.0** (https://rajpurkar.github.io/SQuAD-explorer/). Portions of the fixture text in this research delta are derived from SQuAD; preserve attribution and apply share-alike terms where required. Synthetic actor swaps are new contrastive research examples, not original SQuAD worker questions.
