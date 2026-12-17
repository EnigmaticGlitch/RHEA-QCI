# RHEA-UCM-PMR/QCI v0.33 — Native Contextual Rehabilitation
Paul M. Roe / Zadien Labs · 10 December 2026

## Objective and inherited architecture
Complete the evidence lifecycle after v0.32 scoped adjudicated abstention. A valid new support set must be capable of re-opening a disputed dependency without reauthorizing stale evidence or overwriting the old exclusion. The v0.32 harness was rerun and all 44 assertions reproduced. No native recurrence, PMR computation, trust regulation, entropy equation, or Runtime Relativity equation changed. Native RUM/PMR, support hierarchy, temporal source history, encrypted memory substrate and CAS persistence are retained.

## Evidence and authority policy
A fixed dependency scope has explicitly provisioned recovery-source identities with distinct symmetric keys. A key is not proof of real-world source independence. Sources that participated in the original dispute (incumbent root sources and blocked contenders) cannot qualify for recovery even if provisioned. At least two eligible sources must provide new original observations, verified through the inherited RHEACryptoMethod, received and applied strictly after the previous exclusion or revocation. Declared event and validity times must be at least the corresponding horizon. Only current, non-retired roots qualify; replay or a correction of an old root does not provide a fresh original observation. Post-cutoff active corrections from qualified sources may veto agreement but do not count toward the minimum fresh-original requirement.

All current qualifying post-cutoff values AND sigma values must agree exactly in this research policy. An active qualifying correction that disagrees prevents rehabilitation. Numeric agreement is a conservative eligibility rule, not proof of truth or independent corroboration. Old historic claims, including claims from original disputants, remain excluded from support. This proposal requires no unresolved blocked source. A threshold of distinct preprovisioned adjudicator keys must authenticate the exact proposal in the rehabilitation-v33 domain, separate from exclusion votes. The proposal binds endpoint, complete policy fingerprints (inherited source policy is bound to the checkpoint), exact anchor, dependency, exclusion digest, cutoff step/horizon, fresh source event digests, and deterministic candidate. A changed anchor requires new votes. The proposal selects one root (lexicographically smallest root ID) from matching claims: because all share a declared dependency, no duplicated numerical weight is introduced. The remaining claims are witness data, not native observations.

## Native projection and revocation
For admitted claims A(V,K) at validity V and local knowledge K, let X(K) denote historic exclusions committed by K. Let L_d(K) be the one root authorized for dependency d by an active rehabilitation interval (empty before authorization or after revocation). Then:
A*(V,K) = {r in A(V,K): d(r) not in X(K) OR r in L_d(r)(K)}.
The original exclusion is never deleted. The permission is a revocable root-specific authorization, not a time-based automatic lease or blanket lift. Native late-evidence reconciliation admits the new root using the inherited _transaction and native replay; actual recursive values are produced by the existing interpreter. Historical generations are encrypted by inherited RCM; native reconciliation caps replay trust at prior trust. Affected nodes are held, explicit release invalidates freshness, and fresh native calculation is required for export. Old parent support is not automatically restored.

Any newly processed source event touching the same dependency revokes the active authorization before the new claim is applied. This includes a witness or candidate withdrawal, a correction, or an additional observation, even if numerically agreeing with the restored root. A merely scheduled future event does not revoke before its validity time; alternate-relay duplicate does not trigger a new disposition. Revocation removes the candidate's direct support, recursively invalidates its delivered support, preserves claim history, and returns to abstention. No replacement occurs without a wholly new recovery cycle. This conservative revocation rule may abstain unnecessarily, but makes automatic authority oscillation impossible within the tested pathway. It does not prove global stability under adversarial traffic.

Both rehabilitation and revocation are committed with native state, source cursors, historical claims and encrypted authorization records in one inherited segmented CAS generation. Recovery reauthenticates all persisted quorum packets for exclusion and rehabilitation. Revocation records bind source, exact event digest, sequence, application step and horizon. Pre-/post-commit process exits exercise the transaction boundary, not physical power loss.

## Experiment
One persistent receiver across separate subprocesses, six source identities (a,b,c,e,f,g), two relay keys, three preprovisioned adjudicator keys, two required. Initial a=.3 and b=.9 share a dependency, c=.5 is independent. Quorum excludes shared dependency. Original disputant a later claims .7 but cannot qualify. Fresh e=.7 and f=.7 agree; fresh g=.8 disagrees, then corrects to .81 (still vetoes). Authenticated withdrawal of g's correction removes the disagreeing claim. Matching e,f now qualify but remain withheld until a separate quorum. At horizon 14 one root is rehabilitated and explicitly revalidated. A scheduled witness withdrawal at horizon 20 revokes it and removes parent support. A second cycle at horizon 21 needs new e/f original roots (.65) and fresh quorum; a subsequent contradictory b=.2 event revokes again. Independent c and unrelated branch remain available.

Reproducible Linux harness: python audit_v33.py. Hash-pinned nested predecessor and base native interpreter; Python, cryptography, patch, POSIX flock, /dev/shm. CPU control-plane workload; no CUDA device detected and no accelerator performance claim. Synthetic keys generated and supplied over stdin, no private keys shipped. Checkpoints encrypted via inherited RCM, stored proof packets reauthenticated during recovery; synthetic results are plaintext and not independently verifiable without ephemeral test keys. Audit receipts are in-memory authenticated roundtrips. Temporary RAM runtime files removed normally, not a guarantee of secure erasure.

## Results
**58/58 new assertions passed, 58/58 in-memory native RCM receipt roundtrips, 48 subprocess calls.** The unchanged v0.32 harness separately passed 44/44.

| Boundary | Observed |
|---|---|
| Original disputant offers fresh numeric agreement | Cannot qualify |
| Single witness or alternate relay replay | Insufficient |
| Fresh qualified claim disagreement | Blocks proposal |
| Corrected still-disagreeing claim | Blocks proposal |
| Two agreeing fresh sources | Proposal only; no automatic restoration |
| Single/duplicate vote, old authorization domain, altered candidate | Rejected |
| Stale anchor and changed recovery scope | Rejected |
| Pre-/post-commit rehabilitation process termination | Atomic recovery |
| One newly authorized root | Native admission, no duplicate weighting |
| Original exclusion and historical views | Preserved |
| Release alone | Cannot export |
| Future witness withdrawal | No premature revocation |
| Due witness withdrawal | Removes restored local and parent support |
| Pre-/post-commit revocation process termination | Atomic recovery |
| Replay after revocation | Cannot requalify |
| Second cycle with fresh evidence | Independent authorization, prior revocation preserved |
| Subsequent contradicting claim | Revokes again; no automatic retry |
| Independent branch | Continues native propagation |

| Native local diagnostic | Excluded baseline | Revalidated cycle 1 | Revoked | Cycle 2 (held) | Revoked again |
|---|---:|---:|---:|---:|---:|
| psi | 0.425 | 0.65875 | 0.425 | 0.61625 | 0.425 |
| phi | 0.2125 | 0.435625 | 0.2125 | 0.414375 | 0.2125 |
| delta | 0.425 | 0.44625 | 0.425 | 0.40375 | 0.425 |
| trust | 0.87 | 0.87 | 0.87 | 0.87 | 0.87 |
| mu | 0.4 | 0.5 | 0.4 | 0.483333333 | 0.4 |
| sigma | 0.0353553391 | 0.0288675135 | 0.0353553391 | 0.0288675135 | 0.0353553391 |
| pmr | 0.707025 | 1.07145381 | 0.707025 | 1.02036548 | 0.707025 |
| horizon | 10 | 14 | 20 | 21 | 21 |
| archives | 1 | 2 | 4 | 5 | 6 |
| roots | 1 | 2 | 1 | 2 | 1 |
| parent | 1 | 2 | 1 | 1 | 1 |

PMR changes reflect changed admitted inputs rather than proof of factual improvement. The independently supported baseline returns exactly in this controlled sequence after both revocations. Trust remains unchanged; no automatic promotion or trust gain.

## Limits
Fixed declared dependency and local target, not semantic claim matching or factual truth verification. Qualified sources are trusted provisioned identities, not independently verified real-world sources. Agreement in value and sigma is a deliberately conservative synthetic criterion; collusion or identical copied claims may pass, so only one root obtains native weight. A correction can veto but not independently qualify as a fresh original. Old disputed claims cannot be rehabilitated directly; this implementation reopens a dependency using new roots, retains its permanent exclusion history, and does not restore all former support. There is no generalized recovery of individual historic evidence identities, automatic timeout, external clock proof, or claim of stability under arbitrary future evidence. A malicious authorized source may trigger repeated abstention by introducing due same-dependency claims; there is no universal liveness theorem. Quorum or qualifying evidence absence deliberately retains abstention. All other runtime failures remain fail-closed. Ancestor scope is inherited and fixed; no general graph claims. Exact-anchor quorum can be invalidated by ongoing traffic. Symmetric verifier can forge; no nonrepudiation, independent rollback protection, remote consensus or cryptographic certification. Existing v0.32 checkpoints are not migrated in place. Finite inherited quotas plus 128 rehabilitation intervals. No natural-language benchmark or novelty assertion follows from this synthetic evidence.

Parent SHA-256: ee83d65f858d5add4490259eade110336520adc768a83b8cabf9c1bbe4b7c55e.
