# RHEA-UCM-PMR/QCI v0.30 — Native Distributed Temporal Reconciliation
Paul M. Roe / Zadien Labs research series · 10 December 2026

## Research question
Can independent RHEA histories agree on valid evidence without enforcing numerical state equality? This extends v0.29's authenticated federation and v0.28's transactional substrate. It uses the native v0.26 reconciliation and RUM/PMR interpreter. No recurrence, entropy equation or trust gain was changed.

## Mechanism
Each authenticated original event contains a source-declared event time, validity start, source sequence and provenance. Logical ticks are nonnegative signed-64-bit-range integers. The receiver records its acquisition step and horizon; application records the logical step and horizon; the existing CAS revision orders durable commits. A trusted caller advances the local validity horizon monotonically. The future event queue is persisted with the native state and separate receive/application cursors. Received events have per-source nondecreasing validity starts; equal starts follow source sequence. Events due in a single drain are processed by (validity start, source ID, source sequence). Across drains or late arrivals native admission order is preserved, not reordered globally.

Let H be the receiver's horizon, K a receiver-local knowledge step, and V an arbitrary validity cutoff. Let E_s denote source s's sequential authenticated events. The evidence projection A(V,K) is obtained by folding the events with valid_from <= V and received <= K by source sequence: observe adds the immutable root, correct replaces it, withdraw removes it. This is an authority projection rather than a new numerical fusion equation. Its invariant is set(native local roots) = keys(A(H,current knowledge step)); source application cursors equal the count of locally received due events. Historical queries report evidence as known at a prior step, not reconstructed historical interpreter state. Prior native generations are preserved by inherited encrypted archive; current local and parent state use the unmodified native interpreter.

A source-declared event timestamp is independent of the validity date (e.g. correction created at tick 40 retroactively valid at tick 10). The exercise uses a simulated logical horizon, not synchronized physical clocks. A source's timestamp is authenticated as a claim, not independently proven. Receipt/application step is not wall time, and CAS revision is not a cross-node clock.

## Runtime Relativity grounding
v0.16 evaluated native Eq21 signed clock ratio 1+ln(1-T)/ln(1+S), Eq22 effective speed with normalized c0=1, and a diagnostic Eq24 variance proxy. Those results showed negative and undefined Eq21 cases. We therefore do not use Eq21 as a chronological scheduler or silently turn signed/undefined runtime ratios into positive duration. v0.30 separates validity and acquisition clocks from the native recursive trajectory so that future investigation of equations 21–25 can proceed without corrupting chronology. It does not implement physical time dilation or a new runtime-relativity equation.

## Executed results
Run `python audit_v30.py` after extraction in a Linux Python environment with inherited cryptography dependencies, patch, POSIX flock and /dev/shm. The harness reconstructs the pinned v0.14 interpreter and inherited modules from the byte-identical v0.29 archive. Independent local receiver stores are recovered in distinct subprocesses; keys randomly generated and supplied on stdin. Every assertion is sealed and opened via existing RHEACryptoMethod in memory. The plaintext JSON is synthetic evidence; no ciphertext receipt or key persisted for later replay. Temporary runtime state/logs in RAM filesystem are removed on normal completion, not guaranteed erased. CPU execution; no CUDA device detected, no accelerator benchmark; scalar stateful operations do not justify pretending hardware acceleration.

| Test | Result |
|---|---|
| Opposite arrival order, equal active roots | Pass |
| Initial native metrics differ | Pass |
| Late correction changes valid evidence | Pass |
| As-known prior view preserves old evidence | Pass |
| Future withdrawal and observation remain pending | Pass |
| Source-validity regression / local horizon rollback | Rejected |
| Duplicate over alternate authenticated relay | No mutation |
| Legacy event protocol | Rejected |
| Precommit termination advancing horizon | Prior horizon and pending queue recovered |
| Postcommit termination advancing horizon | Applied withdrawal recovered |
| Current local and parent support convergence | Pass |
| Independent arrival/application history retained | Pass |
| Unrelated native context unaffected | Pass |
| Same-tick queued activation | Deterministic in tested batch |
| Cross-source dependency conflict during activation | Entire activation rejected; previous horizon restored |

**45/45 assertions passed, 45 in-memory authenticated receipt roundtrips, 36 subprocess calls.**

### Native measurements
Both receivers acquired identical roots (.3 and .9) but in opposite order. At horizon 20 before correction, receiver 1 had Psi=.80325, Phi=.401625, Delta=0, PMR=1.2379975; receiver 2 had Psi=.36975, Phi=.376125, Delta=.01275, PMR=.7048518353125. Both trusts .72 and both mu=.5. The PMR difference is path dependence, not evidence disagreement. After retroactive correction .3 to .5 and withdrawal of .9 at horizon 50, both have Psi=.425, Phi=.2125, Delta=.425, trust=.72, mu=.4, sigma=.035355339059327376, PMR=.707025. Each preserves four archived local/parent generations and differing acquisition/application logs. The unrelated context remains PMR=.346884. Recovered contexts remain held for explicit release and fresh native calculation before export.

A subsequent pair of scheduled observations received in opposite orders activate together at tick 60, producing identical local root order and native state in this controlled case. New observations do not automatically propagate to parent contexts.

## Boundaries and next investigation
No general order-independence theorem, distributed consensus, network transport, physical clock synchronization, independent source timestamp verification, or prose QA generalization demonstrated. A source may issue backdated validity only at or after its preceding declared validity start. Horizon is trusted local administrative input; receiver-local knowledge steps are not comparable across nodes. Queries may project scheduled future evidence, not predict outcomes. A scheduled dependency collision can block advancement; it fails atomically but no authenticated cancellation/repair of a pending event has been implemented. Multi-source dependency semantics remain declared, not independently verified. Source keys are symmetric and trusted provisioned, so no nonrepudiation. Local CAS anchor rollback remains possible. No physical power-loss validation or cryptographic certification. Fixed local root target, single-owner execution, 1024 event total quota plus inherited root/archive quotas. The invariant compares root identities, not proof of external truth. Initial and final native agreement is only for the tested sequence; equal evidence alone does not authorize equal outputs. Next target: pending-event conflict recovery and cross-source contextual authority, then independently anchored temporal commitments.

Parent SHA-256: 229e70e56808bb54c1593f736d4d0a9e45f990d12bf8b0484a952038157aeb1d.
