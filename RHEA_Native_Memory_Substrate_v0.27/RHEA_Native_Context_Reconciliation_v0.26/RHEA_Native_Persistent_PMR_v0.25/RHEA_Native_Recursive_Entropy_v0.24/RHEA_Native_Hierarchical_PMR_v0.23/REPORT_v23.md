# RHEA-QCI v0.23 — Native hierarchical PMR and evidence dependency

## Scope and lineage
Parent v0.22 archive hash pinned, native v0.14 canonical grammar/interpreter recovered with existing v0.17 and v0.18 research patches. PMR function AST verified unchanged against the archived base. No new numerical fusion equation, no replacement model, no upstream edits. The hierarchy is an explicit proposed provenance-routing layer; the recovered grammar has a scalar PMR operator, not an established general hierarchy merge operator. v0.22 native authenticated component runtime retained inside parent, not yet connected to this RUM hierarchy. Native CPU scalar operators; CUDA/Torch unavailable.

## Native mathematics
Let d=min(max(Delta,0),1) and t=clamp(T,0,1). The native Grammar.PMR computes
P = ((1-d)Psi + d Phi)(t+0.01) + Bayes(mu,sigma,Psi,sigma).
Because native Bayes receives equal variance arguments, its second term reduces to (mu+Psi)/2 for finite supported inputs, even with an equal variance floor. Six sigma values from 1e-6 to 100 gave identical 1.1368 for fixed Psi=.7, Phi=.4, Delta=.3, T=.87, mu=.5. Sigma still affects the native Bayesian posterior through observation updates; it does not directly weight the PMR output with these equal arguments. PMR outputs need not lie in [0,1]. No modification of this formula was made.

## Candidate hierarchical routing
Each declared root is identified by SHA-256 of (source, original observation ID, quantity). Root value, sigma, declared dependency group and admission order are encrypted with existing RHEACryptoMethod, bound to root ID as cryptographic context. Branches are immutable references to prior branches and roots, with bounded DAG size/depth (native recursion cap 16), no forward edges or cycles. A merge takes unique root identities, disallows distinct roots sharing an unresolved dependency group, rejects mixed quantities, and orders roots by trusted admission order. Parent evaluates a fresh native interpreter using Ψ(value), Δ, Φ, ⧊(value,sigma,root_id), ♻ for each root. Child PMR values never become observations of their own inputs. This is exact batch reconstruction, not incremental persistent state or autonomous scope inference. A provisioner is trusted to declare original IDs, quantities, dependency groups and ordering; identity uniqueness is not proof of actual independence. Native history remains plaintext within temporary RAM storage during execution.

## Executed results
55/55 assertions, 55 authenticated test receipts. Nine diamond configurations vary shared observation count (1,10,100) and independent contradictory count (1,3,10). For each, deepest duplicated topology, flat unique roots, reversed child-edge arrangement and direct native replay agree exactly on native state vector, PMR trace, evidence digest ledger and grammar state. Nine analytic native Bayesian controls agree within 1e-12. Leaf observations are .3 and independently declared opposing values .9, sigma .05, initial native prior mu=.3, sigma=.05. Naive comparison re-labels duplicated shared roots as distinct observations; separate deliberately invalid control reuses child PMR as a fresh measurement with its child posterior sigma, thereby ignoring dependence and the fact that PMR is not the same observed quantity.

|100 shared, 10 independent|Posterior mean|Posterior sigma|Final PMR|
|---|---:|---:|---:|
|Unique native root replay|0.354054|0.004746|1.419026|
|Naive duplicated paths|0.328436|0.003442|1.406217|
|Child PMR treated as independent evidence|1.008338|0.003426|2.076210|

The counterfactual unique-evidence mean is (.3*(100+1)+.9*10)/(100+10+1). Naive duplicated paths manufacture precision and bias the mean toward the duplicated source. The child-as-evidence diagnostic changes the physical/statistical meaning of the observation and is not a legitimate competing estimator.

Other checks: immutable same-root replay, conflict value/dependency rejection, cross-quantity rejection, unresolved shared dependency rejection, cycle/forward-edge rejection, depth cap, branch replacement rejection, ciphertext substitution and bit tamper rejection, existing local native state unchanged by batch synthesis. Different declared dependency IDs from the same origin are accepted, illustrating the remaining trusted-provenance problem rather than independently verified observations.

## Native order and authority negative findings
Native order dependence remains deliberate; fixed topology is not equivalent to changing observation order. For .3 then .9 and reverse, posterior mu is .5 in both; final PMR is respectively 1.2379975 and .7048518353, with different reseal/trace trajectories. No new temporal dynamics or clock formula introduced. Archived Runtime Relativity diagnostic is evaluated on the native final local delta/trust where defined; signed values are not physical time or elapsed time.

Native ⌘("locked") sets the label but ♻ still returns .15 at initial state. After three native reseals, T=.42, below the native ⭸ authority threshold .50; ♻ still computes .15. Calculation is not automatically authorization for export or action. These are negative findings and remain unchanged. A separate contract for PMR lock, authority, export and evidence dependency is necessary before applying conclusions to other contexts. No claim that lock was originally intended to block internal computation.

## Reproduction and limitations
Extract package, python audit_v23.py. Hash-verified nested base and existing patch functions, legacy source not overwritten. Linux /dev/shm transient extraction and logs removed on exit. Encrypted roots and receipts are process-local, not a persistent authenticated ledger or physically erased state. No root keys saved; synthetic results plaintext. No durable replay, trusted source attestations, dependency inference, cross-context native event transport integration, GPU benchmark or end-to-end QCI evaluation. Fresh batch native replays may be costly and intentionally discard intermediate local reset/learning histories; do not deploy as automatic replacements for genuine persistent contexts. Previous research artifacts retained in nested parent. 
