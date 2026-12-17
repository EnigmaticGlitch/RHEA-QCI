# RHEA-QCI v0.19 — Native polyphasic context and regime separation
## Provenance and scope
Unmodified v0.18 parent archive, v0.9 polyphasic archive and v0.10 hybrid archive, and recovered polyphasic_ROM source included and SHA-256 pinned. The v0.9 archived federation source matches the independently materialized polyphasic_cellular_federation(3).py byte-for-byte (d7542e9be7ae37b9af72af3c63922a18ed60e7b3283b858ede2809506efef53b). Original GUI source not executed at top level; AST extraction runs original numerical functions without GUI/log initialization. ROM likewise extracted. v0.18 candidate reconstructed from v0.14 plus exact v0.17 and v0.18 patches. No upstream or native source modifications in this stage. Explicit multiple interpreter instantiation and routing are diagnostic assembly, not recovered hierarchical PMR runtime or autonomous semantic routing. Hybrid archive inspected, not rerun (historical RecursiveBehaviorEngine dependency missing from its archive). Run python audit_v19.py with Python 3, NumPy, SciPy, pandas and cryptography on Linux. CUDA/Torch unavailable; AVX2-capable NumPy host; no explicit AVX2 kernel or performance claim.

## 1. Original federation
Native connected components depend on T > .45 and size >=20, not phase_tol=.45. Native federation increment per cluster is 0.10 * mean(T) * cos(circular mean phase). This is spatial coupling, not evidence identity.
| constructed 8x12 field | native cluster sizes | v0.9 phase-aware diagnostic sizes |
|---|---|---|
| opposite (32 cells phase 0, 64 phase pi) |96|32,64|
| wrap (+pi-.1 and -pi+.1) |96|96|
| gradual bridge 0..pi (adjacent .286 rad)|96|96|
| low-trust gap |32,32|32,32|
Native opposite-phase experiment applies -.08 to both sides even though the minority at phase 0 would receive +.08 in the existing phase-aware diagnostic. Circular local distance handles wrap, but a chain of locally compatible cells can span pi and still merge. The diagnostic is not established native code. The original classifier labels all 96 high-entropy (S=1.2), high-trust (.8), zero-discrepancy cells coherent because later assignment overwrites earlier chaotic label; its labels are visualization-only.

## 2. Actual native spatial dynamics
30 runs, 5 seeds x 3 topologies x shock/no-shock, 24x24 lattice, 60 steps = 1,800 lattice steps / 1,036,800 cell updates. Same initial numeric state in each pair, one +.6 perturbation to Psi[12,3] before step 1.
| topology | mean maximum absolute right-strip difference after step 1 | after step 60 |
|---|---:|---:|
| native joined |9.86105e-6|.02154123|
| native low-trust gap |0|.00512950|
| previous v0.9 phase-aware diagnostic |3.50560e-8|.00287056|
Right strip: columns 14..19, all rows, mean over seeds of maximum difference. Periodic Laplacian couples neighbors irrespective of trust, so low-trust gap does not enforce strict isolation. Federation can propagate influence immediately across a connected component. Phase-aware grouping reduces propagation in this synthetic setup but does not guarantee isolation. No parameter tuning or source correction here.

## 3. ROM identity loss
Original build_cluster_agent_rom and simulate_cluster_agent_rom received synthetic 10-frame tables produced by two distinct 4x4 regime assignments with identical global fractions and mean S/T. All four resulting arrays (local E/T trajectories and global predictions) exactly equal. It has three macro-agent categories, not per-cluster persistent IDs; no spatial/identity input. It cannot reconstruct the original arrangement by these aggregates alone. This is a representation limitation, not a failure of its stated mechanical reduced-order purpose.

## 4. Explicit context separation with native v0.18 candidate interpreters
27 combinations of n=10,50,100 observations in A=.3; m=10,50,100 in B=.9,-.9,3. Separate A, B, pooled A+B, and A-only counterfactual. 7,301 observation steps including 20-step reseal case; each observation executes Ψ,Δ,Φ,⧊ with explicit .05 sigma and declared evidence ID, ♻. No PMR output fed back. A's entire state dataclass and grammar state deep-compared before/after B; on first return compared scalar state, full Ω entries, provenance digest map and grammar state to counterfactual A-only. All 27 exact. Local PMR histories preserved if no local reseal. Max absolute A return mean error vs .3 = 5.55e-17; pooled maximum 2.4107142857142843. 
| n=m=100 | A retained mu | pooled mu after first new A | A retained trust | pooled trust after first return |
|---|---:|---:|---:|---:|
|B=.9|.300000|.597030|.87|.87|
|B=-.9|.300000|-.294059|.87|.57|
|B=3|.300000|1.636634|.87|0|
For B=.9, A posterior sigma=.004975185951, Ω=100, evidence IDs=100. Pooled pre-return sigma=.003526728079, Ω=200, IDs=200. Pooled precision increased despite mixing contexts. Separate estimates are legitimate only if the contexts really represent distinct conditional quantities, not a means to avoid contradictory evidence. Labels known to harness, no autonomous recognition or inference policy. Same identity replay inside A prevented additional precision, but new identity in B accepts locally even if same source used in A; cross-context synthesis would require dependency tracking, not summing posteriors as independent. No context merge or hierarchical PMR recursion asserted.

## 5. Reseal and Runtime Relativity
After 10 A and B observations, B explicit native reseal; full A state unchanged, B Ω=0 with Bayesian evidence ledger retained; B own T=.57, Δ=0. A T=.87, Δ=.0007114913344; normalized Eq21 ratio -2867.547294 (S=stored Δ proxy), B undefined. No shared physical/global clock or time scheduler; local dormant context was not advanced by routing, merely frozen as external diagnostic. Domain rules retained.

## 6. Security/results
48 synthetic aggregate receipts authenticated using archived RHEACryptoMethod; 48 wrong-context decrypt attempts rejected. Key and receipts process-local; plaintext synthetic report/results; interpreter logs in RAM filesystem removed at exit. No encrypted durable checkpoint or trusted source identity claimed; no physical zeroization claim. Existing v0.18 provenance ledger and trust authority limitations remain. Next target: native scoped trust-bus coupling and protected context identity/epoch, using the existing RecursiveMemory entity/coupled_entities paths rather than equating spatial phase clusters with semantic scopes. Need prove authorized context links and evidence dependency propagation before automatic return/selection. No claim of general semantic reasoning, novelty or release readiness.
