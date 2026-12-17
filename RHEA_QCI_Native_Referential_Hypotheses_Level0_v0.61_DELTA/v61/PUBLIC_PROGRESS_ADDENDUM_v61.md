# RHEA-QCI: Beyond Pattern Matching — Public Research Progress Update

**Zadien Labs | December 12, 2026 | Experimental v0.61**

The long-term objective of RHEA-QCI is a native dynamical-computation system that can compete with—and potentially replace—language-model architectures. Its immediate objective is more measurable: an auditable Level 0 controller that constructs a limited meaning representation, decides whether evidence supports an output, and changes its behavior when evidence changes.

Brain-scale simulations have reached tens of billions of modeled neurons, yet neuron count alone is not evidence of intelligence, and a wiring diagram does not specify every cell's dynamic computation, plasticity, or role in cognition. A fully faithful human brain simulation may require data and theory not yet available. **RHEA's program does not require a neuron-by-neuron copy of the brain**. It tests whether specific computational capabilities—identity, recursion, memory, uncertainty, error correction, and evidence-bound decision-making—can be engineered and measured directly.

## What changed in v0.61

RHEA now has a bounded *cross-sentence referent hypothesis* operation. In the controlled sentence pair "The bridge was inspected. It was restored in 1946," the system can reconcile "It" with the unique prior subject, construct a dated proposition, and seek an authoritative PMR decision. If the evidence mentions two competing possible referents, it asks for disambiguation or abstains rather than guessing.

A second operation permits a **source-defined** relationship such as "In this report, refurbish means restore." This does not teach RHEA that the terms always mean the same thing. It only allows a localized equivalence when the text explicitly defines it and the event's participant and date still match.

The new Level 0 controller has an actual response interface. It can return an authorized answer with a citation, request additional evidence, request disambiguation, abstain, or revoke a prior output after a correction. Its uncertainty baseline tracks anomalous increases and decreases; that metric **never overrides PMR evidence admission**. A tamper-evident ledger records its decisions.

## What the tests showed

| Evaluation | Earlier v0.60 | v0.61 | Conclusion |
|:--|--:|--:|:--|
| 138 controlled development cases | 120 correct | **138 correct** | Controlled semantic improvement |
| 4,518 inherited regression cases | 3,539 correct | **3,539 correct** | Exact compatibility; zero changes |
| 37 previously exposed mixed questions | 13 correct | **13 correct** | No new transfer |
| 25 previously exposed natural questions | 12 correct | **12 correct** | No new transfer |

The five controller session scenarios passed. A total of 4,723 encrypted audit receipts were successfully authenticated, with ciphertext and context/purpose tampering rejected. The source hierarchy and prior selected baseline were preserved; no upstream repository was changed.

**The limitation matters as much as the gain:** controlled examples improved, but neither previously exposed natural-language set improved. v0.61 does not yet understand unfamiliar prose generally and is not a deployable LLM replacement. Revocation in the controller is at the output-permission layer; persistent PMR root revocation remains a research target.

## The next test

The next problem is no longer another punctuation or verb-list expansion. It is **native semantic structure induction**: learning reusable proposition relations from grounded examples without introducing a transformer, while rigorously protecting participant identity, negation, quotation scope, and correction state. Success requires improvement on a new, human-authored and genuinely source-disjoint evaluation set, not just on constructed demonstrations.

The intended direction remains: **observe → represent → reconcile → authorize → act → learn**, with measured reliability and auditability at each step.

---

**Evidence status:** v0.55 frozen; v0.56 selected research baseline; v0.57–v0.61 experimental. This update supplements the full December 12, 2026 v0.60 public progress report and the detailed `REPORT_v61.md`.

**External scientific context:** *Simulation and assimilation of the digital human brain* (Nature Computational Science, 2024; PubMed PMID 39702784); Dorkenwald et al., *Neuronal wiring diagram of an adult brain* (Nature, 2024, DOI 10.1038/s41586-024-07558-y); Shiu et al., *A Drosophila computational brain model reveals sensorimotor processing* (Nature, 2024, DOI 10.1038/s41586-024-07763-9).
