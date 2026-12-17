# Native architecture audit for RHEA-QCI v0.62

## Scope and recovery

Read-only inspection of authenticated ancestor source archives recovered under `rhea_research/v55`, with original module bytes copied under `audit_inspection`. SHA-256 identities are in `extracted_manifest.json` and `native_backend_audit_v62.json`. No parent implementation or prior evaluation results were edited. Original bootstrap patches the v0.14 interpreter during reconstruction; the grammar equations below are from the unchanged v0.14 `grammar.py`, not a replacement numerical model.

## Prior induction is real and must not be relabeled

**v0.44 `semantic_induction.py`** already performs supervised anti-unification of source/question pairs. It proposes `<X>` for one shared lexical anchor and `<A>` for an answer, requires at least two distinct source statements, anchors and answers, retains the most specific literal skeleton for identical supporting IDs, vetoes rules that match labeled negatives, and submits eligible rule identities through the original PMR gate. Inference replaces the one anchor and answer, with remaining surface tokens fixed. It does not discover arbitrary independent actor, patient and predicate roles.

**v0.50 `relational_induction.py`** already has typed query fields (`subject`, `predicate`, `tail`, operator, answer type), contrastive rule induction and morphology. It requires at least three distinct source/anchor/answer supports, at least two predicates for morphology, and quarantines any operator key producing a wrong labeled candidate. Its parse and source-match operators remain handwritten. It learns which operator transitions may transfer; it does not induce the entire multi-role surface layout.

The defensible v0.62 difference is therefore **learning reusable source and question layouts with multiple separately typed role variables from explicit span groundings**, rather than introducing induction for the first time or merely adding more named operators. If role annotations are supplied, say so: answer-only labels do not identify a unique actor/patient interpretation.

## Exact existing PMR admission contract

`semantic_context.gate(root, timeline, reason, sentences, question)` accepts one list of candidate proof dictionaries per evidence step. A proof contains `value`, `citation`, optional `anchors`, and a `key`. Citation and anchors are source-sentence indices. Equal normalized values are reduced to the earliest cited proof; multiple different values become no selected support. The gate itself is not a semantic role resolver, so role ambiguity must be reconciled before this call.

The gate hashes the full selected proof, question, primary source sentence, and every source sentence named in `anchors`. That digest becomes **one** encrypted immutable native observation, encoded as `value=1.0`, `sigma=0.05`, `dependency="query"`. This is a structural diagnostic encoding, not a calibrated truth probability. `anchors` gives authenticated source dependency binding; it does not allocate individually retractable observation roots for each anchor.

The native gate creates linked local and parent `ReconciledPMR` contexts, reconstructs native state when support changes, and allows propagation only when trust is at least 0.50, PMR mode is open, a root exists, and the local state is fresh. New v0.62 answers should additionally check exact answer/citation equality, matching nonempty local/parent roots, and original-source substring witnesses. No new confidence score or model-support count should substitute for this gate.

For rule admission, preserve the existing v0.44/v0.50 procedure: the rule ID is the candidate value; one grounded training source is primary, all other supporting sources are anchors, and the proof key binds the learned schema plus training IDs/source digests. Record the returned native state and roots. The model artifact must preserve rule IDs and support hashes; answer proofs should include the admitted immutable model/rule identity in their proof key.

## Actual native mathematics in this path

The original `native_pmr.observe` executes the native glyph sequence `Psi(value)`, `Delta`, `Phi`, Bayesian update with the immutable evidence identity, and PMR calculation. These call the original canonical Grammar rather than a new approximation:

- Psi uses 0.85 times the scaled observation plus 0.15 times the preceding Psi.
- Delta is an absolute first difference for this call path; a curvature option also exists.
- Phi is the configured weighted equilibrium of Psi and its predecessor.
- Bayesian updating uses the original variance-weighted mean and precision update.
- PMR blends Psi/Phi according to bounded Delta, multiplies by bounded trust plus 0.01, and adds the original Bayesian estimate.
- Trust loss is bounded; reconciliation applies native trust loss if a reconstructed trajectory would otherwise exceed prior trust.

These computations operate on structural observation codes. They do not establish that an English interpretation is true. Correctness of the semantic compiler and admissibility of its grounded inputs remain necessary.

## Revocation boundary

`ReconciledPMR` already supports within-instance `correct`, `withdraw`, `unlink`, reconciliation holds, encrypted historical generations, and sticky invalidation of earlier delivered roots. However, `semantic_context.gate` constructs and closes a fresh instance for each call. The v0.61 Level 0 ledger therefore does not acquire durable cross-call root revocation simply by calling this gate. State durability and independently retractable semantic dependencies require explicit additional integration and should not be claimed by a v0.62 grammar experiment.

## Runtime backend finding

The original `system_relativity` detectors were executed in this workspace: Python 3.12.16; Torch unavailable; CUDA unavailable; NumPy AVX2 feature available. CUDA then Torch are unavailable here; NumPy can use the AVX2-capable fallback for numeric array work. The canonical grammar and symbolic matcher use scalar Python/math, so AVX2 availability must not be reported as proof that the entire inference path was vectorized. No CUDA speed claim is supported by this environment.

## Recommended acceptance conditions

1. Keep explicit actor, patient, predicate, time, scope and polarity bindings separate; preserve all original byte offsets.
2. Never interpret agreement on a date string as agreement on event identity.
3. Fail closed on unknown or competing full-clause alignment, unmatched content, scope, correction, and negation.
4. Require diversity of grounded examples and a recorded negative-contrast check before native rule admission.
5. Freeze rule data and code before opening prospective cases; do not fit to the prospective answers.
6. Preserve parent-positive behavior for comparability while separately reporting the inherited errors; zero new errors is not zero total errors.
7. Store model lineage, source support hashes, admission traces and rollback history without changing the frozen parent build.
