# RHEA-QCI v0.66: Faster Native Reasoning, First Compositional Transfer

**Zadien Labs | Paul M. Roe research program | December 13, 2026**  
**Status: bounded, verified research candidate; not an unrestricted language-model release.**

The RHEA-QCI experiment advances two practical requirements simultaneously: keeping the original RHEA-UCM/PMR authority mechanism intact, and testing whether a non-transformer language architecture can become more efficient and learn reusable meanings.

## Measured progress

- **Code efficiency.** Four bounded caches of original pure semantic operations and safe early pattern checks reduced mean inference latency by **33.7%** in a balanced 320-execution, warm, same-process CPU experiment (36.16 ms to 23.98 ms). Every measured question retained its original answer/citation. This is a local benchmark, not a production-wide guarantee.
- **Structured generalization.** A native supervised model learned four explicitly witnessed nominal-to-verb relations from 16 annotated examples across two source structures. When tested on new entities and dates, it answered **32/32** supported questions with exact citations. It correctly rejected **168/168** constructed confusable or unseen-predicate negative questions. The previous engine obtained **168/200** total; the candidate obtained **200/200** on the same frozen synthetic evaluation.
- **Decision preservation.** An independently authenticated, final-source-hash-bound replay of **5,688** inherited rows kept **every answer and citation unchanged**, including all **4,608** previously correct decisions. No new wrong emission or lost correct decision was measured.
- **Host resilience.** The Linux memory governor completed replay in **14** authenticated single-worker segments, at most **1,062.78 MiB** observed peak worker resident memory. An interrupted tool session left no orphan worker; only authenticated committed segments counted. No new out-of-memory event occurred.
- **Integrity checks.** The release includes **5,688** encrypted individual decision receipts, **14** authenticated resource-journal entries and **41/41** passing focused security/semantic tests. The verification keys are provided privately and are not in the public research ZIP.

## What RHEA learned

Consider a grounded document stating: `The inspection of the amber bridge took place on April 8, 1971.` A question asks: `When was the amber bridge inspected?` The earlier research runtime may abstain because it does not reconstruct the nominal-event relation. The new model can apply a previously supported `inspection -> inspected` correspondence to a new bridge and date, then submit the exact source span to the unchanged native RHEA planner and factual proof gate. A trained structure suggests what to investigate; it does **not** have permission to answer merely because a word appears related.

The examples and semantic annotations were **researcher-authored**, and all evaluated sentences were **developer-constructed**. This is not blind natural-prose generalization or the independent invention of semantic rules. RHEA does not yet reliably understand arbitrary new predicates, unfamiliar clause structures or unrestricted conversations. Existing historical errors remain in the inherited corpus; matching a historical decision does not mean every historical decision was correct.

## RHEA-UCM continuity

The original RHEA native calculations, PMR admission, semantic decision boundary, interpreter and SRE equations have not been rewritten. The system remains bounded: the historical parent answer is always preserved, new structured hypotheses require fresh exact evidence and PMR roots, and uncertain or unauthorized claims are withheld. The CPU optimizer does not cache persistent decision authority, and its short-lived caches clear after each request. Resource admission continues to use actual memory limits rather than misinterpreting signed Runtime Relativity diagnostics as positive elapsed time.

## Next target: v0.67

Build native recursive semantic abstraction that transfers beyond trained predicates and templates. Freeze a genuinely new, independent corpus with human-authored questions; hold out whole lexical and syntactic families; challenge actors, patients, attribution, date dependencies, negation, conflicts and previously unseen prose. Compare accuracy, citation support and abstention against the parent RHEA variants and strong transformer baselines. Only admit a candidate that demonstrably improves new evidence-conditioned answers without losing established correct decisions or authorizing unsupported outputs.

**Research conclusion:** RHEA-QCI is measurably faster in the tested CPU path and has gained a small but executable compositional learning capability, with the original decision boundary and the complete inherited replay preserved. The larger objective of general semantic intelligence remains open.

**No upstream repository was edited.** The delta package contains code, model, frozen fixtures, raw records, encrypted receipts, source hashes, verifier and complete technical documentation. Keep separately provided private keys confidential.

> We don't fight entropy. We shape it.
