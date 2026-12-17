# RHEA-UCM-PMR/QCI v0.32 — Native Contextual Adjudication
Paul M. Roe / Zadien Labs · 10 December 2026 · research build

## Objective
Resolve the v0.31 unresponsive-source boundary without giving a timeout, PMR score, majority of evidence sources, or arrival order authority to select truth. The v0.31 harness was rerun and passed its 62 assertions. v0.32 implements scoped adjudicated abstention: a previously provisioned independent quorum may exclude a disputed dependency from active support while retaining every immutable claim and its history. This permits revalidation of remaining evidence without requiring cooperation from the blocked sources. No native numerical operator, trust gain, PMR recurrence, or Runtime Relativity equation was replaced.

## Exact authority model
A trusted local provisioner configures two of three distinct 32-byte adjudicator keys (implementation permits threshold 2..16), distinct from source, hop and checkpoint keys; configured dependency scope is explicitly allowlisted. Distinct keys are a technical constraint, not proof that real-world people or their judgments are independent. The policy fingerprint includes endpoint, key fingerprints, scope and threshold, and is checked on recovery.

The proposed action is solely exclude_dependency. Its authenticated proposal binds endpoint, policy, exact committed anchor, local target, quantity, dependency, currently blocked event digests, and currently admitted root IDs in the disputed dependency. Any intervening committed event invalidates old votes, including horizon-only changes; votes are collected as a batch, not ambient grants. A threshold of distinct adjudicators must authenticate exactly that proposal using inherited RHEACryptoMethod and separate purpose. Quorum authorizes withholding support, not a factual finding. The incumbent and contender are treated symmetrically. No automatic timeout or evidence-weighted vote. The encrypted quorum packets and decoded decision are persisted with native state and reauthenticated on recovery.

For an admitted root projection A(V,K) at validity V and knowledge step K, let X(K) be the set of dependency exclusions committed by K. The active evidence projection is A'(V,K)={r in A(V,K): dependency(r) not in X(K)}. Prior knowledge cuts retain pre-exclusion views. Native reconciliation removes the local direct support of the disputed dependency and recursively invalidates dependent deliveries using v0.26 _transaction. Independent local and ancestor support is not altered; ambiguous direct support in an ancestor outside the local feed causes the proposal to fail closed. New claims in an excluded dependency may be registered as immutable claims and may undergo source-authorized correction/withdrawal, but never become active support. The original conflict logs, source sequences, registry, historical generations and adjudication evidence remain intact. Exclusion is intentionally sticky; no automatic re-admission or lift protocol is introduced. Affected contexts are still held until explicit release invalidates freshness and native calculation succeeds.

The native interpreter remains the only numerical reasoning mechanism. Authority projection and quorum validation are protocol rules, not a new fusion equation. There is no inference that an admitted source claim is factually true. The dependency-gated eligibility API returns abstain_excluded, abstain_conflict, abstain_missing, abstain_unvalidated, or eligible_evidence. The last status means native evidence/authority gate passed, not verified linguistic correctness. Internal PMR diagnostics are not answers.

## Executed audit
The harness reconstructs hash-pinned native v0.14 interpreter and inherited patch chain from v0.31 archive. One persistent receiver recovered across separate subprocesses; four evidence sources, two relays, three provisioned adjudicator keys. A=.3 incumbent, B=.9 contender with subsequent correction to .8, D=.3 identical numeric claim sharing the same declared dependency, C=.5 independent, and B's later independent .6 observation. B and D provide no resolution controls. At horizon 25 both B and D are quarantined; at horizon 1000 no automatic takeover occurs. A 2-of-3 authorized proposal at horizon 1001 removes disputed dependency support, including incumbent; independent C and B successor remain. Historical as-known view remains unchanged. Later excluded correction, withdrawal, observation and alternate relay replay do not restore the excluded support. New out-of-scope dependency conflict still holds; unrelated branch exports independently.

| Test | Result |
|---|---|
| Unresponsive sources; time passage alone | No automatic resolution |
| Identical numeric claim sharing dependency | Not counted as independent evidence |
| One voter / duplicate voter | Rejected |
| Source impersonation of adjudicator | Rejected |
| Altered proposal / mismatched vote / damaged packet | Rejected |
| Stale anchor proposal | Rejected |
| Abrupt process exit before commit | Old hold and anchor retained |
| Abrupt process exit after commit | Exclusion and quorum evidence recovered |
| Disputed incumbent and contenders | No active support; no winner selected |
| Causal correction and independent successor | Processed without source resolution |
| Historical view and registry | Preserved |
| Release without fresh calculation | Rejected |
| Independent native propagation after revalidation | Passed |
| Later correction, withdrawal, observation, replay | No resurrection |
| Changed provisioned scope | Rejected on recovery |
| Unrelated new conflict | Remains held; independent branch remains live |

**44/44 new assertions; 44/44 native RCM authenticated in-memory audit receipt roundtrips; 36 subprocess calls.** v0.31 reproduction passed its 62 assertions separately. No latency benchmark.

| Native local diagnostic | Before conflict resolution | After scoped exclusion | After native revalidation |
|---|---:|---:|---:|
| Horizon | 25 | 1001 | 1001 |
| Psi | .46325 | .57375 | .57375 |
| Phi | .295375 | .393125 | .393125 |
| Delta | .33575 | .36125 | .36125 |
| Trust | .87 | .87 | .87 |
| PMR | .7730179858333333 | .9676876458333333 | .9676876458333333 |
| Admitted local roots | 2 | 2 | 2 |
| Parent roots | 1 | 0 | 2 |
| Disputed dependency eligible | no | no | no |

Initial roots are A,C. After abstention they are C and B's unrelated successor; same count does not imply same evidence. Native state change is not a claim of increased factual correctness. Two affected native generations archived. The old parent support is invalidated, then only independent current support is retransmitted.

## Important limits
Scope is declared dependency identity in a fixed local context, not semantic contradiction detection. Numeric equality does not prove duplication, numeric disagreement alone does not prove falsity. The independent quorum is provisioned by trusted local policy, not inferred from truth, and requires available authentic keyholders. If quorum is unavailable, scope is absent, or ambiguous ancestor support exists, affected contexts remain held. Other branches can continue under inherited v0.31 behavior. Permanent exclusion can remove valid evidence; it is conservative abstention, not a permanent factual judgment. Lifting an exclusion or arbitrating a factual winner is not implemented; new authorization design and evidence tests would be required. Symmetric keys do not provide nonrepudiation; keyholders and trusted receiver verifier can forge. No remote consensus, independent monotonic anchor, external identity attestation, general graph scope, semantic QCI benchmark, physical power-loss proof or certified cryptography. Stored v0.31 checkpoints are not migrated in place. Quotas remain finite; registering excluded claims consumes registry capacity. All other native/storage failure classes remain fail-closed. Exact-anchor vote binding can require renewed votes under active traffic. No universal liveness theorem.

## Reproduction and retention
Run `python audit_v32.py` on Linux with Python, cryptography, patch, POSIX flock and /dev/shm. Native control-plane workload executed on CPU, no CUDA device detected, no GPU or AVX performance claim. Synthetic keys passed over stdin, temporary runtime logs in RAM filesystem removed on normal exit; no guaranteed secure erasure. Checkpoints encrypted with inherited native RCM; quorum vote packets retained and reverified inside the recovered endpoint, not independently verifiable from the result JSON without the ephemeral test keys. Synthetic results JSON is plaintext; audit receipts authenticated in memory. No upstream repository modification. Complete predecessor zip preserved byte-for-byte.

Parent SHA-256: fb23b7cf292771c794a9295e56ec1156352810fb11166dc0795328099382101d.
