# RHEA-UCM-PMR/QCI v0.29
## Native Federated Authority and Contextual Revocation
**Zadien Labs research build · 10 December 2026 · local process validation**

### Purpose
Extend v0.28 transactional substrate across independently executing receiver instances without replacing the native recurrence, trust, evidence regulation, PMR, or contextual reconciliation mathematics. Federation is an authority/transport boundary, not an alternative reasoning engine.

### Architecture
An externally provisioned 32-byte source key authenticates the original event, independent of the relay. A distinct hop key authenticates the enclosing sender/receiver transport and sequence. Both layers use the inherited RHEACryptoMethod; random salts bind each authenticated context. The receiver checks source route, exact next hop sequence, source sequence, schema and quantity before admitting evidence. Source-root identity binds source, original evidence ID and quantity. Correction and withdrawal use the existing registry and v0.26 native reconciliation of dependent local and parent contexts. The endpoint commits native state, source/hop sequence cursors, canonical event digest ledger, and externally provisioned policy fingerprint together through the v0.28 segmented CAS checkpoint. Recovery holds contexts until fresh native calculation. No raw keys persist in the checkpoint.

For origin s and next expected sequence q_s, a valid event with q=q_s advances the origin cursor once. If q<q_s, the canonical digest must match the recorded digest; only the new hop cursor advances. If q>q_s, the event is rejected with no advancement. Corrections and withdrawals are source-namespaced. This is a protocol invariant and does not change RHEA's mathematical update rules.

### Executed validation
Run: `python audit_v29.py` from the extracted directory on Linux with Python, inherited native runtime dependencies, POSIX flock, patch and /dev/shm available. The audit reconstructs the pinned v0.14 interpreter and successive native patches/modules from the nested v0.28 archive, then launches separate processes with independent local stores. Two receivers, two relay channels, two provisioned sources; 27 recorded worker calls (including explicit crash workers as counted by the audit); 41 successful assertions with 41 in-memory native RCM receipt roundtrips. No durable receipt ciphertext is included; results JSON contains only synthetic audit data. No timing or accelerator benchmark was run. CPU control-plane workload; CUDA/Torch/AVX2 would not accelerate the demonstrated protocol invariants.

| Test boundary | Observed outcome |
|---|---|
| Alternate relay duplicate | Exact native state unchanged |
| Old transport replay after restart | Rejected |
| Cross-recipient packet, unauthorized source route, forged source, equivocation | Rejected |
| Original source correction | Local and parent reconciled |
| Withdrawal | Local and parent support invalidated |
| Withdrawal received before prerequisite correction | Rejected without consuming cursor |
| Ordered catch-up | Exact native state agreement |
| Unrelated context | Unchanged |
| Old observation relayed after withdrawal | No resurrection |
| New event re-admitting withdrawn root | Rejected |
| Other provisioned source attempts withdrawal | Rejected |
| Abrupt exit before checkpoint | Old state restored; retry applies once |
| Abrupt exit after checkpoint before acknowledgment | New state restored; replay rejected |
| Changed provisioned policy on recovery | Rejected |

### Convergence snapshot after correction and withdrawal
Both receivers have identical local and parent native metrics: psi=0.425, phi=0.2125, delta=0.425, trust=0.72, entropy=0.425, mu=0.4, sigma=0.035355339059327376, PMR=0.707025, one active evidence root at each context. Actual PMR counts: local 3, parent 1. The unchanged unrelated context has PMR=0.346884. All contexts are held following recovery; numeric state agreement is not authority to issue a fresh answer. Transport cursors and storage revisions differ by route history, as expected. This demonstrates convergence for the same ordered source history, not arbitrary cross-source schedules.

### Scope and unresolved boundaries
Symmetric verification keys enable holders to forge origin events; this is trusted provisioner authentication, not public-key nonrepudiation or remote identity attestation. Key rotation/membership changes, independent monotonic anchors (local anchor rollback remains possible), durable sender outbox and authenticated acknowledgment receipts, multi-source ordering, remote network transport and revocation broadcast remain unimplemented. An offline receiver must receive the missing source events in order. Source-event history is bounded at 4096 per source; native root/archive quotas also apply. The implementation assumes a trusted single-threaded in-process caller, immutable provisioned policy maps, and fixed local target; mutation failures require closing and recovering the endpoint. The audit tests abrupt process exit at the commit boundaries, not host power loss or hardware durability. Declared evidence dependency is not independently verified. No production cryptographic certification, adversarial network audit, fresh prose/QCI benchmark or novelty/priority claim follows from these results. The native cryptographic primitive itself was not independently audited here.

### Preservation
Parent archive SHA-256: 1a2c22b7c727086d4cc034b08077498d264d1943402231ad18bf919488271bda.
Native v0.14 base SHA-256: 0e59e6ddaa6c5b0fe27aeaa77a067c0d73d072aeeca38678b4c82c2b17055c91.
New files: federated_authority.py, audit_v29.py, results_v29.json, REPORT_v29.md. Prior archive retained byte-for-byte.
