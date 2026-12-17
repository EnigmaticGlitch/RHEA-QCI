# RHEA-QCI v0.28 — Native segmented transactional Memory Substrate

## Scope
Hash-pinned v0.27 parent, native RUM/PMR mathematics, scoped native components, reconciliation and v0.27 state codec preserved. New bounded storage/commit adapter; no upstream repository changes. Existing RHEACryptoMethod for each encrypted segment and manifest, using the v0.27 explicit externally provisioned master-root adapter. No new cryptographic primitive, no external certification or claim of hardware-backed rollback resistance.

## Segment and commit protocol
Serialize explicit native state through existing typed JSON codec. Bound total to 64 MiB and count to 256 by default, 256 KiB segments, configurable within native record limit. Header binds revision, prior manifest digest and fresh random 32-byte salt. Each segment sealed using distinct authenticated context (header, kind, index), native RCM purpose pmr-segment-v28; manifest sealed separately under pmr-manifest-v28 and commits exact ordered segment digests and lengths. Native authority counters remain below automatic rollover in supported sizes. Content-addressed files are written with temp-file flush/fsync, atomic rename, directory fsync. Reader authenticates expected manifest, all segments and exact byte lengths before deserializing; missing/modified segments fail closed, no implicit fallback. Full serialized payload is currently held in memory.

Commit publishes manifest and chunks before trusted anchor compare-and-swap. CAS validates expected current pointer and increments exactly one revision. Commit verifies prior state before staging. Local test FileAnchor uses flock and atomic pointer replace in a separate directory; lock is an honest-process coordination model, NOT an independently secured anchor, remote service or hardware monotonic counter. External key custody and independent anchor protection remain deployment requirements. Old committed checkpoints remain intentionally available by explicit archival anchor.

## Executed benchmark
46/46 validation assertions and 46 native encrypted in-process receipts authenticated. Two actual scoped native contexts and 4,500 actual native PMR glyph calculations to generate a large native history (not synthetic byte padding). Initial serialized payload 1,595,417 bytes, 7 encrypted segments; above native 1 MiB single-record cap. Exact serialized roundtrip and full active interpreter/grammar and RecursiveMemory state restoration in separate Python process. Native live QMF reference restored, authority held. Timing on shared RAM-backed CPU host, single trial: native calculations ~0.196 s; initial commit ~0.209 s; load ~0.128 s. Not a disk/power-loss benchmark, GPU or general throughput claim.

## Abrupt process termination
Actual separate Python worker exits using os._exit(77) without interpreter or file cleanup at injected boundaries. Default recovery selects authenticated trusted pointer; checks complete old or new native PMR history length.
| Boundary | Recovered state |
|---|---|
| After first segment durable | Previous |
| After manifest durable | Previous |
| Before CAS | Previous |
| Anchor temp file synced, before rename | Previous |
| After anchor rename, before directory fsync | New |
| After anchor directory fsync | New |
| After CAS returns | New |
7/7 termination points selected expected complete state. After anchor rename result applies to process termination on this filesystem, not a proof that unsynced rename survives power loss. Two real writers rendezvous after staging against same expected pointer: exactly one CAS winner, loser conflict; one revision advanced and winner complete. Final revision 4 (five committed generations including genesis). No distributed consensus or multi-host authority claim.

## Integrity and maintenance
Segment substitution, corruption, missing segment, wrong key and stale expected pointer rejected; active pointer unchanged. Explicit old archival anchor retrieves original state. Deliberate local anchor rollback successfully reactivates old valid checkpoint, demonstrating remaining trust boundary. New exclusive maintenance lock excludes compliant committing writers while collecting orphans. GC walks and authenticates entire committed ancestry before removing unreferenced content-addressed files/temporary files in dedicated store directory. 40 retained committed objects, 33 abandoned/loser objects removed in test; maintenance lock remains. Active and initial history still recover exactly. Missing historical segment aborts maintenance before deleting anything. Separate anchor temp files left for trusted anchor service maintenance. No production deletion outside dedicated test directory.

## Limits and next target
Native state snapshot coverage and recovery restrictions inherited from v0.27. Fresh native producer and QMF keys, audit-only old counters; no raw old key reuse. Individual sealed historical generation size remains bounded by original native RCM cap; checkpoint segmentation does not remove per-generation cap. No actual power-loss or hardware disk test, no independent monotonic anchor service, no remote durable identity, federated revocation, or concurrent native component execution. File-lock model Linux-specific; not Windows-native production package. Whole-state serialization uses bounded resident memory and explicit supported state types. Native logs in RAM test tree; no physical erasure guarantee. External master key retained in process only for this audit; no secrets or actual ciphertext checkpoints distributed. Synthetic results plaintext. CUDA/Torch unavailable, native scalar/NumPy CPU path. Next: federated source authority/encrypted revocation and externally managed anchor, then native synchronization and held-out end-to-end QCI evaluation.

Reproduce: extract, python audit_v28.py on Linux with Python, NumPy, cryptography, native dependencies and patch executable. Audit uses RAM-backed temporary source/checkpoint/anchor directories removed automatically. Complete parent lineage retained.
