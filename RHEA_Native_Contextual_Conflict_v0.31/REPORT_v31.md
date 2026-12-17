# RHEA-UCM-PMR/QCI v0.31 — Native Contextual Conflict Resolution
Paul M. Roe / Zadien Labs · research build · 10 December 2026

## Scope
Resolve the v0.30 safety/liveness failure before further federation work. The prior harness was rerun: all 45 assertions reproduced, including a scheduled dependency collision causing a complete activation rollback and preventing horizon advancement. v0.31 isolates that exact collision class, **not** every possible runtime failure or semantic contradiction. No numerical recurrence, PMR mathematics, trust regulation, or entropy equations were replaced.

## Native architecture
The unchanged source-authenticated event envelope, hop envelope, temporal horizon, immutable root registry, native PMR interpreter, v0.26 support reconciliation and v0.28 segmented CAS persistence are retained. v0.31 adds a source-lane quarantine and authenticated resolution records. A source's received cursor R_s remains separate from its processed cursor P_s (the inherited field named applied now includes explicitly canceled events). Only the known dependency collision is isolated before registry mutation; arbitrary native exceptions still abort the whole transaction.

For a due event e of source s with sequence P_s, let C(e) be the set of active native roots sharing its declared dependency. If e is a novel observation and C(e) is nonempty, record the exact event digest, conflicting root IDs, dependency, receipt step and horizon; do not admit the root or advance P_s. Hold local and every reachable ancestor, invalidate freshness, and continue processing other source lanes. Later events of the blocked source remain pending in sequence, even if independent; this conservative causal isolation does not guess their dependency on the disputed event. Existing native roots remain provisional internal state, not a finding that incumbent evidence is true. Native calculation, release and propagation are denied for affected contexts until the conflict has been resolved. Independent branches remain usable.

Let B be the set of blocked sources and Reach(local) the reflexive ancestor closure in the native support graph. Affected contexts are Reach(local) when B is nonempty and empty otherwise. Resolving one lane does not remove the hold of a different lane. The trusted release operation invalidates freshness; fresh calculation and authorized propagation are still required. No automatic repeated attempts, replacement, trust elevation, or winner selection on the basis of time or PMR score.

For admitted view A(V,K), fold only events with disposition applied, application step <= K and validity start <= V by source sequence. Canceled and pending claims remain in the authenticated history but are excluded from the admitted evidence projection; this v0.31 view intentionally no longer forecasts future claims. Invariant: set(native local roots)=keys(A(H,current step)). For each source the received history is gapless, and terminal dispositions form a prefix [0,P_s). A blocked event matches the first undisposed digest. These are authority/persistence invariants, not new RHEA numerical equations.

## Resolution mechanism
A separate domain of inherited RHEACryptoMethod authenticates a source-specific monotonic control sequence and exact canonical event digests, with two actions:
- cancel_suffix: requires the entire undisposed suffix by its ordered digests. Mark each canceled, advance the disposition cursor, preserve all history, and reserve original root identities against re-admission. A repair is a new source-authenticated observation with a fresh root ID and permitted validity start. This avoids orphaning a correction of a canceled root.
- retry: requires the exact first blocked event digest and absence of the original dependency collision. Subsequent due events of that source can then run through existing native operators in order. If another collision appears, it is separately quarantined.

A source cannot authenticate cancellation or retry for another source without that source's key. A control replay fails the monotonic sequence check. All conflict state, source cursors, disposition and control logs, and native runtime are committed together. Recovery restores conflict holds and never automatically releases them. These symmetric keys do not supply independent nonrepudiation. No new cryptographic primitive.

## Executed test design
The audit rebuilds the pinned v0.14 interpreter and inherited patches and modules from the unchanged nested v0.30 archive. Two separate receiver stores, three source keys and two relay keys per receiver; synthetic evidence. Both receivers receive incumbent a=.3 (shared dependency), pending contender b=.9 (same dependency), causal correction b=.8, and independent c=.5. At horizon 25 the temporal cursor advances; a and c are admitted, b is not. At horizon 29 no automatic retry or native oscillation occurs. Both local and ancestor are held, unrelated branch can calculate and export through its own parent. The two branches use different explicit resolutions: cancel the b suffix and submit fresh b2 with independent dependency, or allow incumbent a to withdraw and explicitly retry b, including its correction. Actual process termination before cancellation commit and after retry commit validates atomic recovery across the two boundaries. A further test creates two simultaneous blocked lanes and resolves them separately. Other exceptions remain fail-closed.

## Measured results
**62/62 assertions passed; 62/62 native RCM in-memory receipt roundtrips; 50 worker subprocess calls.** v0.30 reproduction independently passed its 45 assertions, including its expected rejection.

| Boundary | v0.30 | v0.31 |
|---|---|---|
| Scheduled collision | Entire activation rejected | Conflicting lane quarantined |
| Validity horizon | Stalled | Advanced through 25, 29, 30 |
| Independent source | Could not activate in failed batch | Activated in same batch |
| Conflicting root admission | Rejected | Rejected before mutation |
| Affected local/ancestor | No dedicated persistent hold for conflict | Explicit held/freshness invalidated, calculation/release/export denied |
| Unrelated branch | Not tested for progress during failed advance | Native calculation and export succeed |
| Resolution | No pending-event repair | Authenticated exact-digest cancellation or retry |
| Automatic takeover | Not applicable | Prohibited, including after incumbent withdrawal |
| Multiple conflicts | Not handled | Clearing one preserves remaining hold |
| Recovery | Horizon transaction atomic | Hold, cursors, disposition and resolution transaction atomic |
| Revalidation | Native inherited hold | Explicit release invalidates freshness, new calculation required |

| Measured native state (local; diagnostics only) | Held at horizon 29 | Cancel + repair + revalidate, horizon 30 | Retry, horizon 30 |
|---|---:|---:|---:|
| Active roots | 2 | 3 | 2 |
| Psi | .46325 | .7494875 | .74375 |
| Phi | .295375 | .52243125 | .478125 |
| Trust | .87 | .87 | .87 |
| PMR | .7730179858333333 | 1.18105675843125 | 1.1688619791666666 |
| Archived generations | 0 | 0 | 3 |

The two resolution scenarios intentionally have different active evidence, so identical PMR is neither expected nor a success criterion. The quarantined candidate was never admitted and could not inflate native evidence count. Arrival, conflict, cancellation and retry records persist even when no native generation is created. PMR values are not probabilities or externally verified truth.

## Limitations and remaining safety/liveness boundaries
This is a bounded result for declared same-dependency observations, fixed local target and its ancestor closure. It does not detect arbitrary textual contradictions, independently verify provenance/dependency labels, choose a correct claimant, or resolve overlapping conflicts in a general graph involving multiple dynamic ingestion targets. A blocked source's entire causal suffix waits; its other independent events do not progress until resolved. Unresolved affected outputs remain intentionally unavailable. A source that disappears or refuses resolution can hold its context indefinitely; explicit independent authority policy, scoped adjudication and threshold/timeout behavior need separate design and tests. No automatic timeout override was added. Prior incumbents are not declared factually correct; scope is evidence admission and authorization. A competing valid-time claim can be scheduled, but the admitted view excludes unapplied future events. Old v0.30 checkpoint migration is not implemented; this is a clean v0.31 candidate over the preserved v0.30 code lineage, not an in-place storage upgrade. In-process runtime objects and provisioned policy are trusted, not a sandbox against direct mutation. Local anchors remain rollbackable; no remote network, consensus, nonrepudiation, physical power-loss or cryptographic certification claims. Only explicit native operator exceptions associated with the preflight-known collision are handled; native/storage faults still fail closed. Quotas are inherited (1024 events total, 1024 controls, native root/archive limits); quota exhaustion not an availability guarantee.

## Reproduction and security
Run `python audit_v31.py` after extraction on Linux with Python, patch, cryptography, POSIX flock and /dev/shm. The archive pins v0.30 SHA-256 92ca054bec1334de800edef54637f89dbf54c53915ad3e46e1625941025ac8cf. The harness creates randomized synthetic keys and independent process stores, provides keys through stdin and encrypts checkpoint state through inherited native RCM. Synthetic result JSON is plaintext, audit receipts are authenticated in memory rather than saved ciphertext, runtime logs in temporary RAM filesystem are removed normally; no guarantee of secure erasure. CPU control-plane test; no CUDA device detected, no parallel numerical workload or performance claim. No upstream repo modification.
