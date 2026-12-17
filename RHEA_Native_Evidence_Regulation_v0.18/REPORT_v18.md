# RHEA-QCI v0.18 — Native evidence-dependent regulation (research candidate)
## Scope and provenance
The v0.17 archive is embedded, hash-verified, and unmodified. The audit recursively verifies v0.16 and v0.14; it applies the v0.17 patch to both variants and the v0.18 candidate only to the latter. No upstream changes. The candidate changes three native source files (grammar.py, rum_grammar.py, rhea_interpreter.py); it uses the existing TrustGain/TrustLoss, Bayes, PMR, Ψ/Δ/Φ APIs and authority/reseal logic. Provenance argument is a proposed RUM extension, not previously canonical; the trust floor correction is also a proposed semantics change, not an assertion of original author intent. No autonomous decision algorithm, new gain coefficient, new trust threshold, regime classifier, or time scheduler added.

Reproduce on Linux with Python and cryptography: extract and run python audit_v18.py. Both branches executed on scalar CPU; CUDA and Torch unavailable; host AVX2 capable. No throughput comparison.

## 1. Progressive trust
Original T'=clamp(T+a,T_c,1), where T_c=.5238818643275749. Candidate T'=clamp(T+a,0,1); a>=0 and finite, T finite in [0,1]. Loss likewise validates nonnegative finite amount. Hinge unchanged in existing loss/reseal conditions; recursion gate remains .50, not the hinge.
| Initial T | v0.17 default gain | v0.18 default gain | v0.18 default calls to T>=.50 |
|---:|---:|---:|---:|
|0|.5238818643|.01|50|
|.12|.5238818643|.13|38|
|.27|.5238818643|.28|23|
|.49|.5238818643|.50|1|
|.50|.5238818643|.51|0|
|.87|.88|.88|0|

Five previously accepted malformed gain/loss variants (negative gain, negative loss, infinite gain/loss, negative ♇ gain) rejected without state change. Explicit ⚖(1) still permitted: this is an arithmetic operator, not authenticated authorization; the patch does not make trust gain evidence-gated or prevent callers invoking it repeatedly. No untrusted RUM deployment recommended.

Repeated 3-observation disturbances at steps 15,40,65 with 90 total observations. Native observation pulse sequence; explicit default gain after known nonsurprise observations is an oracle-labelled diagnostic only.
| shock | v0.17 final T | candidate final T |
|---:|---:|---:|
|1.2|1|1|
|-.9|.76|.76|
|3|.7338818643|.22|
The correction intentionally slows recovery after deep collapse. All 450 passive observation rows per build identical; 270 explicit-gain rows per build measured. Prior v0.17 point-of-use gate and provenance retained.

## 2. Bayesian uncertainty and provenance
Require explicit observed value and measurement sigma. Omitted uncertainty no longer silently reuses posterior sigma (a semantically different quantity). Existing two-argument call remains supported for callers such as rhea_ucm/interpreter.py; it is untracked and can count duplicate observations. Proposed optional third argument is a caller-declared unique evidence identity. A SHA-256 hash of identity maps to hash of canonical numeric mean/sigma; same id+payload leaves posterior unchanged, conflicting payload rejects. The original Gaussian fusion equations remain unchanged. Signed zero normalized; nonfinite result rejected before state update. The ledger is per interpreter and retained over interpreter reseal/save/reload because posterior survives as well. It is not a cryptographic identity authority; hashes are not encryption, source authentication or proof of independence. Producer must supply authentic stable IDs; arbitrary new identities can inflate precision. Two-argument calls bypass dedup. No bound, concurrency control, rollback protection, migration of existing posterior evidence, or authenticated persistence added; these remain blockers. Existing plaintext native logging and state saving expose data, including identity in expression logs.

| 100 calls at x=.3, s=.05 | sigma | mean after one new .9 |
|---|---:|---:|
| v0.17 omitted sigma | 1e-6 | .30000000024 |
| explicit sigma, untracked (both) | .004975185951 | .30588235294 |
| candidate same declared identity | .035355339059 | .5 |
| candidate 100 distinct declared identities | .004975185951 | .30588235294 |
Candidate omitted sigma rejected all 100 calls, leaving original prior unchanged. Candidate same-ID calls all returned without error, but only first changes posterior; 99 are no-ops. Final contradiction uses fresh identity on tracked paths. No semantic duplicate detection claimed.

Nested text/RUM checks executed: same identity in Ψ(⧊(...)), Loop(20), conditional, after reseal, after explicit save/reload; no posterior change. Conflicting numeric payload rejected, second source ID with identical value accepted and reduced sigma. This establishes numeric provenance replay behavior inside nested RUM, not natural-language prompt parsing or factual reasoning.

## 3. Regime response
Fixed measurement sigma .05 equal to initial prior sigma; n old independent observations .3, m new independent observations .9. Native Gaussian fusion gives mu=(.3*(n+1)+.9*m)/(n+1+m). 15 regimes (n=1,10,100; m=1,3,10,100,300), candidate and baseline exactly equal and analytic comparison within 1e-12.
| n | m=1 | m=3 | m=10 | m=100 | m=300 |
|---:|---:|---:|---:|---:|---:|
|1|.5|.66|.8|.888235|.896026|
|10|.35|.428571|.585714|.840541|.878778|
|100|.305882|.317308|.354054|.598507|.748878|

This demonstrates evidence weighting, not a regime classifier. A static mean cannot distinguish durable regime shift from conflicting evidence in the same regime; it collapses incompatible observations into an average. The established prior slows legitimate change. New independent evidence sufficient to cross a specified mean is not equivalent to proof of a regime shift. Do not invent a forgetting factor, uncertainty reset, or scheduler. Next: reconcile native polyphasic/PMR context-specific state and regime authority with the existing entropy and reseal lifecycle; retain separate hypotheses and test recurrence only if source supports those semantics. Runtime Relativity remains signed/undefined in the previously documented domains; no temporal gain introduced.

## 4. Evidence and security
1,440 primary observation steps (720 each build), 3,594 regime Bayesian updates (1,797 each), 800 repeated-evidence call attempts (400 each), additional direct, nested, restart and trust-gain checks. 91 aggregate receipts sealed and authenticated in memory through existing RHEACryptoMethod; 91 wrong-domain opens failed. No raw ciphertext/key persisted; synthetic output plaintext, RAM-backed temporary logs removed on normal exit; no guaranteed zeroization. The archive is not encrypted (contains only synthetic research code/results). No claims of production security, accuracy, novelty, or semantic intelligence. Prior archives retained and verified.
