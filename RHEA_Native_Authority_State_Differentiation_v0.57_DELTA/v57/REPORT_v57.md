# RHEA v0.57: Typed Authority-State Differentiation — bounded research continuation

**Zadien Labs research record | 2026-12-12 | Status: experimental, not promoted**

## 1. Continuity and immutable provenance

This experiment begins from the **unchanged** `RHEA_Native_Atomic_Event_Formation_v0.56.zip` (`SHA-256 c7ad9415b64d2c7d730d4b7dc95750f91a9dd8891c6888a6883eca429611e227`). That archive contains the exact prior v0.55 ZIP (`SHA-256 e35078f3d0a0bd651140805f89dca392400d362f16746e053158db33ac9a6fd3`). The selected v0.56 mode is `qualified`: compound delimiter, typed joint nominal, explicit apposition, inherited PMR admission, and output-boundary veto. Neither parent archive nor any upstream GitHub repository was written to.

I independently verified the v0.56 receipt system with the separately held 32-byte key: **4,518 authenticated individual decision receipts**, **12 diagnostic files (53 authenticated chunks)**, **two tamper/wrong-context rejections**, and **4,236 exact inherited output records**. Verified cryptographic integrity establishes the records were not altered under that key; it does *not* independently verify the scientific correctness of their labels or conclusions.

**Baseline terminology:** the 4,236/4,236 inherited metric is *exact output preservation*, not 4,236 correct answers. The frozen v0.56 aggregate reported **3,529 correct decisions / 4,518 mixed test instances**, including **1,243 correctly cited positive outputs**, **0/2,286 unsupported outputs**, and **two inherited answer-span mismatches**. Only **1/40** fresh human-authored temporal questions was answered correctly with a citation. No claim of general linguistic comprehension follows.

## 2. Actual output path and defect

The inherited prototype implements `answer_prompt` and emits a source-constrained value and citation or abstention. It is **not an open-ended language generator**. Its v0.56 correction handling can withhold an answer after a same-owner local correction, but it does not mutate the prior PMR root: the research engine instantiates and closes a native gate per request. A later request can reconstruct the older proof. Additionally, the inherited free-text diagnostic `conflict or no support` mixes lack of representation with a logically conflicting representation. v0.57 must not lower trust or treat lexical overlap as an authorized answer.

## 3. Architecture of the bounded v0.57 delta

Let a source-bound event be `e=(omega, actor, predicate, patient, date, original_span, polarity, provenance)`, where `omega` is the exact contextual owner. Let `rho` denote a native PMR root digest, *not* a textual reason string. A `PROOF_READY` output requires an actual value, valid source citation, and **matching nonempty local/parent PMR root sets**. Typed output states are:

| State | Admissible cause | Effect |
|---|---|---|
| `NO_REPRESENTATION` | No source-bound authorized proof | Abstain; permit subsequent semantic investigation |
| `AMBIGUOUS_REPRESENTATION` | Distinct admissible values, unresolved reference or unverified emission | Keep possibilities; abstain |
| `CONTRADICTORY_EVIDENCE` | Precisely scoped affirmative and explicit negative with identical roles, predicate and date | Abstain; do not fabricate replacement |
| `PROOF_READY` | Source citation and matching native PMR roots | Emit **only** the admitted extractive value |
| `AUTHORITY_REVOKED` | A previously emitted session output is withdrawn and its PMR-root identity recorded as stale | Do not re-emit that root |
| `OUTPUT_TYPE_MISMATCH` | Singular-year request, non-unique interval | Abstain; retain interval only as diagnostic evidence |

The new *typed observation* layer reads structured trace values, native PMR root sets, source-scoped claims, source offset/morphology matching, and typed withheld-hazard data. It **does not parse legacy human-readable reason strings to authorize output**. Exact polarity contradiction is recognized only from independently visible positive and explicit `did not` negative claims, with same owner, actor, patient, predicate morphology and date. The original quotes/reports must remain in their source scope. An unmatched negative is not evidence against the target event. This conservative veto **never creates a proof**.

A separate session ledger maintains an immutable record of decisions with a SHA-256 hash chain:

`h_i = SHA256(canonical_json({previous:h_(i-1), decision:d_i}))`.

Upon an attributable correction, previously emitted *output permission* is withdrawn; native PMR-root identifiers are retained in a session-level revoked set. Re-running the v0.56 gate cannot cause that exact previously revoked root to reappear in the same session. No new date is guessed. **This is not persistent, in-place native PMR revocation and is not yet distributed authority reconciliation**. All session state lives in the research-process memory; no durability is claimed beyond exported records.

## 4. Method comparison

The same twelve investigator-authored controlled cases were evaluated against three methods: unchanged selected v0.56, deliberately overbroad lexical veto, and strict typed source-provenance classification. They include literal proof, actor swap, exact negative, changed actor, changed patient, quoted negative, direct/quoted correction, conflicting years, complementary observation, and semicolon coordination.

| Method | Correct answer or appropriate abstention / 12 | False abstentions / 12 | Decision |
|---|---:|---:|---|
| Frozen selected v0.56 | 12/12 | 0 | Reference |
| Broad lexical `did not`/correction veto | 8/12 | 4 | **Reject**; scope-insensitive |
| Scoped typed provenance + existing v0.56 PMR | 12/12 | 0 | **Retain as an experimental diagnostic/guard** |

The retained method did **not** improve controlled answer accuracy over v0.56; its contribution is differentiated state, explicit source ownership and session-output revocation. Seven additional purpose-authored *session* scenarios (15 transitions) passed: direct deictic correction, exact same-role negative, reported correction, reported negative, changed actor, changed patient and complementary observation. The three-step deictic sequence gave `PROOF_READY -> AUTHORITY_REVOKED -> AUTHORITY_REVOKED`, with values `1931 -> null -> null`. An older PMR proof was not re-emitted after correction.

## 5. Replay method, results and mathematical limits

The attempt to re-execute all 4,518 cases under v0.57 exceeded the available runtime limit before completion. It is **not reported as a successful full replay**. Instead:

1. Authenticate all original v0.56 receipts and diagnostic packets (completed independently).
2. Screen all **4,518 archived v0.56 decisions** for structural conditions under which the new guard could change a previously emitted answer: local/parent root mismatch, missing roots, invalid source index, later `did not`, or raw-prompt citation reconstruction. This is a *derived screen*, not new inference.
3. Select **261** risk-bearing and stratified cases, including **all 40 prior fresh-human questions**, the 42 adversarial cases, the original six raw-prompt cases, v0.56 modified cases, explicit-negative candidate records and sample inherited cases. Re-execute the *actual* v0.56 inference and the typed v0.57 guard. Compare answer and citation with frozen original results and encrypt each new audit row.
4. Keep earlier materials unchanged; do not refit any rulebook or tune on the 40 exhausted human questions.

### Newly executed bounded results

| Measure | Result |
|---|---:|
| Archived original decisions structurally screened | 4,518 |
| Live selected v0.56 cases exactly reproduced | **261/261** |
| Changed answers/citations under v0.57 typed guard | **0/261** |
| Previously correct decisions lost | **0/261** |
| Unsupported answers in executed sample | **0/261** |
| Live typed outcomes: proof ready | 94 |
| Live typed outcomes: no representation | 137 |
| Live typed outcomes: contradictory evidence | 8 |
| Live typed outcomes: ambiguous representation | 16 |
| Live typed outcomes: output-type mismatch | 6 |
| Previous 40-case human test, newly re-executed | **1/40** correctly cited |
| New v0.57 encrypted decision receipts | **261** |
| Additional session transition tests | **7/7 scenarios, 15 steps** |

Across **all 1,245 cached v0.56 emissions**, the archived structural screen found **zero missing native root sets, zero local/parent-root mismatches, and zero positive outputs with a later explicit `did not` record**. Six special raw-prompt records serialize sources separately from the strict prompt string; those six were included in live replay. This screening is a narrow non-regression argument for the *new veto path*, not proof of all language cases, and it does not certify the whole new implementation against untested contexts. Two inherited answer-span errors remain.

The v0.57 engine adds conservative typed logic rather than a new neural model. It made no fresh-human accuracy improvement. It cannot infer arbitrary implicit coreference, compositional semantics, entity identity, multiple event cardinalities or legitimate correction replacements from this evidence. The six-state state machine is *not* a substitute for learned semantic representations. The next substantive research target is **source-bound native semantic abstraction** with candidate hypothesis retention and independently unseen human-authored material; and **native persistent PMR correction/revocation** with cross-request referential continuity. The trust gate threshold and parent equations were unchanged.

## 6. Cryptographic continuity and reproduction

The original v0.56 ZIP and its receipt key remain separate and unchanged. This delta archive deliberately does **not** embed either receipt key or the bulky parent archive. The `RHEA_v57_Receipt_Key.bin` 32-byte symmetric key is supplied separately. Individual v0.57 rows use `RHEACryptoMethod.seal` with context `v57/<original_case_index>` and purpose `semantic-audit`; ciphertext is individually reopened and verified during evaluation. The report, screening, curated, and session artifacts are additionally sealed as chunked authenticated diagnostics; the verification script checks ciphertext, source hashes, contexts and tamper rejection. Plaintext experiment code/fixtures/results are retained for reproducibility, so this is not a promise that *every* artifact is encrypted at rest.

To run: extract the **original** v0.56 archive to a new directory; run `python -B unpack_parent.py`; place the *original* v0.56 key in `v56/` to reauthenticate v0.56. Extract the v0.57 delta **alongside** `v55/` and `v56/`, and keep the v0.57 key in the experiment root (one directory above `v57/`). Execute `python -B v56/seal_diagnostics_v56.py` and then `python -B v57/verify_v57.py`. For new live evaluation, execute `python -B v57/screen_v57.py` then `python -B v57/evaluate_v57.py --bounded`. The full-replay path exists without `--bounded` but **was not completed here**. `python -B v57/sessions_v57.py` replays the contextual continuity tests. The `RHEACryptoMethod` is inherited unmodified and must meet its dependency requirements; Python 3.13.5, cryptography 46.0.4, Torch CPU fallback were observed in this run. No CUDA hardware was available; AVX2 acceleration was not implemented or claimed. No comparative latency or memory performance is claimed.

**Release gate:** v0.55 remains frozen. v0.56 remains the selected, unpromoted research base. v0.57 is a **bounded typed-state experimental delta**, not a promoted general RHEA release. Full inherited replay, persistent PMR-state mutation, unseen semantic generalization, and independent security review remain open.
