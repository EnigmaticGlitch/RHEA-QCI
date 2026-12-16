# RHEA-QCI v0.20 — Native context authority and trust propagation
## Research scope
Parent v0.19 archive retained and hash-pinned; trust modules extracted from its embedded v0.14 research base (v0.17/v0.18 changed language modules only, not these trust subscribers). No upstream edits. Reproduce: extract, run python audit_v20.py (Linux, Python, NumPy, psutil, cryptography). Two isolated subprocesses, original vs opt-in scope candidate. Existing RecursiveMemory's entity_id/coupled_entities pattern extended to MemoryManager and AdaptiveBehaviorEngine; native equations, thresholds, learning rate coefficients, reseal and key lifecycle unchanged. UUID-qualified subscriptions for scoped instances prevent overwrite; default unscoped legacy behavior intentionally retained. Source patch and separate proposed ContextIngress adapter provided, not claimed canonical published RHEA architecture. CUDA/Torch unavailable; scalar native operations/NumPy on AVX2-capable host, no performance comparison.

## 1. Actual trust-spine defects
RecursiveMemory already only consumes own or explicitly coupled entities. MemoryManager and AdaptiveBehaviorEngine originally accept every external entity (excluding own source prefix). Both use fixed subscriber name and the global bus subscribe replaces same-name callbacks. Two systems with three components each register only four callbacks: second memory manager and second behavior engine replace first. Closing first system removes those names, also removing second system's callbacks.
| test | original | scoped candidate |
|---|---|---|
| registered callbacks for 2 systems |4|6|
| remaining callbacks after A close |1|3|
| A process_signal called with B entity |allowed|rejected|
| single A receives unrelated collapse |learning .046→.04232, key versions 2→3, trust history +1|unchanged|
Both versions accept native RecursiveMemory explicit coupling. Raw list of memory values remains intact in all tested cases; native corrective trace retains original damping behavior.

## 2. Authenticated collapse propagation to native subscribers
Two systems A, B; A explicitly accepts parent; B has no external coupling. Each has independent QMF (shared only with its own behavior engine). A and B initialized with .3/.9 raw memory. One authenticated collapse frame per scenario via proposed adapter, with test cooldown reset to isolate event. In table, A/B columns indicate exact effects: learning decreased, one additional QMF key version, one corrective trace entry. Original behavior and key rotation both reach B regardless of target; original RecursiveMemory already respects A/B scope.
| sender entity | baseline behavior/rotation recipients | scoped behavior/rotation/recursive correction recipients |
|---|---|---|
|A|B|A only|
|B|B|B only|
|parent|B|A only|
|other|B|none|
Scoped candidate passes all 24 binary effect checks (3 metrics x 2 systems x 4 scenarios: 9 expected effects, 15 expected no effects). No direct evidence that a collapse is correct simply because it is authenticated. Scope is one explicit directional link, not transitive hierarchy resolution. Existing source-prefix suppression remains; no role authorization for all native operations. If caller shares QMF across distinct contexts, physical isolation is not established.

## 3. Process-local cryptographic context ingress
Prototype adapter provisions independent existing RHEACryptoMethod instances per producer, binds producer to exact source and entity, validates finite numeric frame and T in [0,1], requires next sequence and logical epoch, calls native bus. Reseal increments logical epoch, resets sequence, and invokes native crypto reseal. Old cryptographic records may remain decryptable by native authority but are rejected at the logical gate. Per-producer lock serializes accepted frames. No custom cryptographic algorithm or constants.
12 cases per branch: 5 legitimate accepts, 7 rejected (same record replay, wrong producer, forged source, forged entity, future sequence, modified ciphertext, previous logical epoch). Correct next record and new epoch record accepted; B unaffected by A epoch change. Native bus commit counts checked. Adapter is separate from base bus, tested both branches; 24 cases total, 10 accepts and 14 rejects. The direct public native bus remains bypassable; this is not complete authenticated ingress enforcement. Registration is controlled by trusted provisioner in test; no OS process boundary, remote identity binding, durable counters, crash recovery, key export/rotation protocol, authenticated persistent ledger, or proof of honest evidence. Sequence reserved before native publish: duplicate suppression/delivery failures can consume accepted sequence; no delivery acknowledgment. No changes to native trust maths.

## 4. Outstanding spine problems: evidence and audit integrity
Native frame signature omits metadata and timestamp; duplicate window only compares most recent frame. A synthetic distinct metadata record with identical numeric state is dropped; an exact earlier record separated by a different frame is accepted. Explicit 100s test window ensures deterministic diagnostic, not a proposed production value. Direct bus accepts caller-claimed source names. Native getters expose mutable frame references; modifying returned trust to .123 changes stored latest/history without normal publish. These remain uncorrected, including inside scoped candidate. No automatic cross-context evidence merge should use current global aggregate/duplicate history as independence proof. Prior v0.18 local evidence ledger remains per interpreter, and no cross-context PMR fusion or dependency resolver established. Need immutable frame snapshots and durable provenance-aware event identity before merge or autonomous PMR coordination.

## 5. Runtime Relativity diagnostic
Native per-entity and global aggregation tested on two frames: A(T=.8,S=.2); B(T=.2,S=.8). Eq21 ratio 1+ln(1-T)/ln(1+S): A=-7.82746912; B=+.62036643; global average inputs (.5,.5) produce -.70951129, concealing opposite signed regimes. This uses native frame entropy as supplied synthetic proxy, not physical clock or scheduling. Context-scoped authority and provenance must precede temporal coupling; no new scheduling rule.

## 6. Validation and limitations
40 aggregate synthetic encrypted receipts authenticated (20 per branch); 14 invalid ingress cases rejected plus 10 valid accepts. Native source scope patch is separate from prior language changes; no comprehensive integrated semantic QCI run. Test cooldowns deliberately reset, time behavior not benchmarked. Existing plaintext native logging in RAM temporary directories; keys/receipts process local and released, synthetic results plaintext. No secure erasure guarantee. Previous research retained, no claim of release readiness, semantic reasoning or total security. Next: integrity of native trust frame lifecycle and provenance-aware aggregation, then native hierarchical PMR paths. Existing unprotected direct bus path and legacy unscoped consumers must be resolved before production.
