# RHEA-QCI v0.21 — Authenticated native event lifecycle

## Scope and lineage
Research candidate, not an upstream change. SHA-256-pinned v0.20 and embedded v0.14 native bus and CryptoMethod. The prior v0.20 subscriber scope candidate is retained in the parent archive but not installed into the protected singleton in this experiment. The new subclass retains native commit, history, aggregation, chain-depth/frame limits and subscriber semantics. No change to RHEA-UCM mathematical operators, trust, entropy, recursive feedback, PMR, or Runtime Relativity. No custom cryptographic primitive; existing CryptoMethod used with a separate purpose domain.

## Results
43 assertions passed and 43 synthetic test receipts sealed and authenticated in memory.
| Test | Original native bus | Isolated v0.21 candidate |
|---|---|---|
| Two identical numeric frames with distinct evidence metadata | Second suppressed | Both committed |
| Separated replay | Accepted | Rejected by epoch/sequence |
| Nested dictionary/list mutation from getter | Mutates stored history | Independent snapshot |
| Callback mutates frame | Shared reference in native implementation | Each callback receives isolated copy |
| Direct public publish | Accepted | PermissionError |
| 64 concurrent submissions of identical ciphertext | Not evaluated | One commit |
| Chain bound refusal | Silent drop | Explicit refusal, sequence retry succeeds |
| Subscriber exception | Diagnostic count | Commit receipt distinguishes committed event and callback failure |
| Epoch rollover | No identity check | Old logical epoch rejected, new accepted |
| Reset of history | Administrative operation | Does not reset sequence |

Also checked rejection of forged entity/source, wrong producer, altered ciphertext, future sequence, invalid capability, duplicate JSON keys, boolean numerics, nested nonfinite values, excessive metadata depth/cardinality, reserved metadata spoofing, over-quota producer and closed lifecycle. Native latest/aggregate values unchanged. All tested getter routes and dictionary export isolate stored state; records are internally mutable Python objects, not an immutable persistent ledger.

## Design and reasoning
The transport event key is (producer, logical epoch, sequence). Acceptance requires authenticated ciphertext, provisioned entity and source, exact next sequence, validated frame and bounded metadata. Sequence is reserved before synchronous callbacks to reject recursive replay; a native bound refusal invokes no callbacks and restores the reservation. Committed events are not undone by subscriber failure. Distinct transport identities must not be interpreted as independent factual evidence; one source can deliberately replay a claim using new valid sequences. Native history remains a state trajectory, not a Bayesian sample of independent observations. Numeric storm signature remains available in native legacy mode, but authenticated distinct events bypass its duplicate filter while retaining depth/frame limits; sequential authenticated floods are not prevented by those limits. The candidate adds a default 64-producer cardinality bound. Trusted administrative methods remain accessible.

## Timing
Five trials per mode, 1,000 events per trial. Timing includes frame creation and publication; protected mode includes JSON serialization, native CryptoMethod seal/open, validation, snapshots and receipt construction. No subscribers in timed path. Median of trial means: native 0.005649 ms, protected 0.136393 ms (~24.1x transport overhead, ~0.131 ms absolute). Shared CPU host; no CUDA/Torch present. Scalar transport and cryptographic provider operations use CPU; no claim about GPU, end-to-end QCI latency, or speedup. Raw measurements in results_v21.json.

## Limits and next gates
Opt-in isolated bus, not an OS security boundary. A caller with arbitrary Python execution can access internals or invoke inherited private methods; provisioner and lifecycle object must remain trusted. Native global singleton and internal publishers are not migrated. The lock serializes synchronous callbacks; callbacks must not block on another thread attempting ingress. No durable sequence, restart recovery, rollback resistance, remote identity provisioning, rate limits, exactly-once external side effects, persistent receipt replay, or proof of semantic independence. A process crash after commit can lose acknowledgment. Unexpected internal exceptions are not transactional. History reset is an administrative action, not protected storage. Scope from v0.20 is retained as a separate archived patch. Before native hierarchical PMR fusion: migrate internal producers and subscriber lifecycles to authorized native contexts, then test dependency-aware evidence identity and recovery. No physical time or clock claims.

## Reproduce
Extract archive, run python audit_v21.py with Python 3.12, NumPy and cryptography (native dependencies from parent). Linux /dev/shm RAM-backed temporary extraction; automatically removed. No secret key material saved; synthetic results are plaintext, receipts authenticated in process only. No secure erasure claim.
