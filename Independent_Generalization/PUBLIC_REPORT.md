# ZADIEN LABS | RHEA-QCI
## From associative memory to semantic generalization
18 December 2026

RHEA-QCI research investigates dynamical computation as an alternative to conventional language-model architectures. Recent experimental work has focused on symbolic memory containment, role-sensitive glyph representations and evidence reconciliation.

### Achievements
Earlier project experiments reported a corrected bounded symbolic cache, tensor-factor resonance equivalence, and recovery of 16 historical correct associations while rejecting four historical errors. The current run independently recomputed the historical retrieval decisions from the passages: 16 of 16 selected associations were correct, and combined retrieval improved from 159 to 161 correct out of 203.

### Expanded evaluation
The frozen experimental implementation was evaluated on 11,827 additional SQuAD-derived questions, excluding matching historical question IDs and normalized passages. Of 5,882 answerable questions, lexical and combined retrieval each located annotated evidence in 4,649 cases (79.04%). The associative selector retrieved annotated evidence in 398 of 436 selected answerable cases (91.28%). It abstained on 5,545 of 5,945 unanswerable questions, but selected unsupported candidates on 400. The combined fallback does not abstain.

Across 12,030 questions, execution took 6.102 seconds on CPU, with peak process RSS of 129.28 MiB. AES-256-GCM audit round-trip verification passed.

### Interpretation
Historical recovery is reproducible, but the expanded evaluation does not establish superiority over lexical retrieval. The experiment measures evidence selection, not answer generation, autonomous learning, or full PMR authority. The additional pool was available during earlier project development; independence from every prior architecture version is not established. No external LLM or synthetic training data was used in this run.

The next research priority is evidence-grounded relational representation and authority validation, not promotion of the experimental selector into production.