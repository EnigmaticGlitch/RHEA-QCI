# RHEA-QCI v0.65.0 — Evidence-Scoped Lexical Induction and Encrypted Epistemic Workspace

**Zadien Labs | Research build | December 13, 2026**  
**Disposition: retain as a bounded, test-passing research extension to v0.64.1. Do not claim general-purpose autonomous language understanding or replace the parent checkpoint.**

## Executive findings

An operational, 100%-RHEA-inference-path research extension was implemented against the recovered v0.64.1 hierarchy. The extension accepts narrowly specified, affirmative, source-local lexical definitions; asks the inherited native PMR system to authorize induction and application operations; preserves exact original evidence; and requires a second factual admission through the inherited, unchanged PMR gate. Learned mapping records, conflicts, revocations and output receipts are retained in a local authenticated, encrypted event workspace. A bounded Level 0 JSONL controller demonstrates answer, persistent reuse, revocation and rejection of stale replay. No pretrained transformer, embedding service, external semantic parser or network inference is used.

The experiment **does not** demonstrate that RHEA discovered meanings without explicit teaching, inferred unrestricted grammatical structure, created its own goals, or learned an independently transferable semantic vocabulary. The input grammar and learning policy are researcher-authored and deliberately narrow.

| Result | v0.64.1 comparator | v0.65.0 |
|:--|--:|--:|
| **Unchanged inherited answer/citation replay, 5,688 rows** | 4,608 correct | **4,608 correct; 0 changed outputs** |
| **Constructed explicitly taught lexical cases, 45 rows** | 25 correct | **45 correct** |
| Answerable constructed cases | 0 / 20 | **20 / 20** |
| Negative constructed cases | 25 / 25 | **25 / 25** |
| Functional/integrity assertions | N/A | **32 / 32 passed** |
| New authenticated evaluation receipts | N/A | **5,765** |

These are separately defined evaluations; neither denominator constitutes 5,733 novel human-authored questions. The constructed cases were mutations of an exposed v0.64 development set and were authored/inspected during development, not independently blind. The inherited 5,688 rows overlap prior research sets and contain previously reported cases.

### Research lineage

The selected parent is v0.64.1, *Native Recursive Argument Formation and Decision Selection*, with its frozen repaired quota scheduler. The exact inherited model identifier is `f26125e6255a595c4dcef88b0544d927a2f1c9a72fe0bd44bbd3fc58ff5dbbef`; parent `MANIFEST_v64.json` pins model and source hashes. Source hierarchy and ancestor receipt keys were recovered in a separate scratch workspace. `python v64/verify_v64.py` reauthenticated the original **11,519 inherited decision receipts across 26 recorded runs** before final packaging. Those inherited receipts are historical, and they are **not** the newly sealed 5,765 receipts. No upstream GitHub repository was edited. Original research archives were not overwritten.

## Architecture and mathematical continuity

### 1. Observation and context

The parent semantic runtime retains original source spans, typed event roles, source identities, question roles, and authority states. A fresh document-scoped v0.65 workspace is selected by exact `scope` and an independent 32-byte secret. The extension identifies only literal affirmative definitions of the exact form:

`For this record, "checked" means "inspected".`

Both terms must be short, lowercase alphabetic tokens. The proposed canonical predicate must have a witness in an eligible original factual source using the recovered native morphological family, and source negation/uncertainty filters block unsupported interpretation. Exact source hashes, schema/model identity, original definition and evidence index are retained. The semantics of the definition are **supplied**, not automatically inferred from statistical co-occurrence.

### 2. Decision to learn

Let the candidate structural observations be `b=(b1,b2,b3,b4)` and the producer's observation `x=(sum(b))/4`, with inherited measurement sigma `0.05`. `x` describes engineered *opportunity evidence*, not probability that a statement is true. The extension submits `LEARN_LEXICAL_BINDING`, `APPLY_LEXICAL_BINDING`, `REVOKE_LEXICAL_BINDING`, or `OBSERVE_LEXICAL_CONFLICT` to `native_planner_v64.choose(...)`. Actual native PMR state determines action eligibility and ranking, with retained inherited trust floor `τ >= 0.50`, an open PMR state, and matching, nonempty propagation roots. These action names are a local extension vocabulary, not proof of autonomous invention of operators. No canonical RHEA-UCM mathematical equation was modified.

### 3. Answer formation and verification

The parent v0.64.1 response is evaluated first. If that response is already authorized, it is preserved verbatim. If it is unresolved, revoked, conflicting, or otherwise unsuitable, the extension does not override those gates. Only specifically classified `NO_REPRESENTATION` states with a single exact taught term are eligible for re-investigation. The extension substitutes the taught term in the question solely within an evidence-and-scope-bounded candidate, then separately invokes the original parent engine over the original factual sources (the definition is retained as an independent proof anchor).

A candidate requires all of the following: an authenticated `PROOF_CANDIDATE` **or** `INHERITED_AUTHORIZED` parent proof; exact original factual substring and citation; `authority_matches` under the inherited gate; a matching exact source hash among the teaching witnesses; native PMR authorization for application; and an independent re-admission through the original factual gate using **the original, unrewritten question** with an anchored definition. Planning roots and factual roots must both match their own parents, but are distinct from one another. The extension cannot equate permission to investigate with permission to answer.

### 4. Persistent epistemic workspace and correction

`epistemic_workspace_v65.py` uses local SQLite with AES-256-GCM and a per-workspace HKDF-derived key. Every event includes its own fresh random nonce and AAD binding event number, prior event digest, scope and workspace instance. Events include `BIND`, `DECISION`, `REVOKE`, and `CONFLICT`; an authenticated chain prevents silent edits to individual historical records or middle-of-chain deletions. Source content and definitions are encrypted, though SQLite event counts and database metadata remain visible. The database uses `secure_delete=ON` and synchronous committed writes. No claim of certified secure erasure is made.

A withdrawn definition is tombstoned: replaying the identical previously withdrawn definition cannot reactivate it. Contradictions seen in a later turn are appended as encrypted conflicts and block that alias after the workspace is reopened. The research controller currently **fails closed** on a conflicting alias: resolution requires a fresh, separately identified research scope rather than a guessed winning assertion. The lexical workspace persists across sessions; the Level 0 controller's turn-by-turn `active`, `revoked`, and entropy-baseline state remains **in-process only**.

## Reproducible evaluations

### Frozen inherited replay

Exactly 12 archived research sets were reexecuted case by case through v0.65. Each new result was compared with the archived v0.64.1 *native* answer and citation. The accepted aggregate is **5,688/5,688 exact output pairs unchanged**, including **zero lost correct decisions**, **zero gained correct decisions**, and **zero newly wrong nonempty answers**. There remain **6 unsupported emissions among 3,049 negative rows** and **3 incorrect nonempty emissions among 2,639 positive rows** from the inherited baseline. This is regression preservation, not perfect benchmark accuracy.

| Archived set | Rows | Correct v0.64.1 | Correct v0.65 |
|:--|--:|--:|--:|
| Main regression | 4,518 | 3,539 | 3,539 |
| Development | 264 | 264 | 264 |
| Adversarial audit | 43 | 43 | 43 |
| Legacy | 478 | 432 | 432 |
| Reused v0.62 prose | 48 | 27 | 27 |
| v0.63 controls | 89 | 89 | 89 |
| v0.63 stress | 26 | 26 | 26 |
| Reused v0.63 prose | 32 | 21 | 21 |
| v0.64 controls | 87 | 87 | 87 |
| v0.64 stress | 39 | 39 | 39 |
| v0.64 first prose | 40 | 25 | 25 |
| v0.64 second prose | 24 | 16 | 16 |
| **Total** | **5,688** | **4,608** | **4,608** |

Three simultaneous replay processes exceeded the container's approximately 5.8-GiB memory envelope and were terminated by the host. This was a **resource-scheduling failure**, not an observed semantic error. Their incomplete runs were excluded. The three affected ranges were rerun sequentially and completed with zero output changes. As a result, the final aggregate is built solely from eight complete, nonoverlapping run chunks. The contained `assemble_v65.py` enforces sequence, count, correct-output identity, case uniqueness and source hashes.

### Constructed lexical induction benchmark

The 45-case controlled set changes a predicate in an existing v0.64 question and adds an affirmative, explicitly supplied source-local definition. Twenty cases ask answerable questions; 25 use negative confusable/actor-swapped variants. The fixture file was hashed before the final correction, but the source family was already exposed and test developers saw the questions; it is **not an external held-out generalization test**.

- v0.64.1: **25/45** correct (0/20 answerable; 25/25 negatives).
- v0.65.0: **45/45** correct (20/20 answerable; 25/25 negatives).
- Changes: **+20 correct**, **0 previously correct lost**, **0 newly wrong emitted**.

This gain is primarily a proof of *explicitly taught, evidence-scoped lexical reuse*. It does not show inference of unknown grammar or semantics without definitions.

### Functional, tamper, revocation, and controller checks

**32/32** local assertions passed. Coverage includes native PMR planning and distinct factual root identity; source citation and exact fact retention; authenticated encrypted workspace reopen; cross-turn reuse; duplicate suppression; refusal to transfer to a new unrelated event; exclusion of modal and negated definitions; exact-token source ownership; correction revocation; stale definition replay rejection; conflicting definitions in one request; contradiction arriving in a later turn; contradiction surviving an encrypted reopen; wrong-key rejection; wrong-scope rejection; changed ciphertext rejection; and original v0.64 answer preservation. The CLI additionally produced the expected answer, reuse, revoke, and stale-replay refusal actions. No full penetration test, multicore consistency stress campaign, or independent semantic benchmark is claimed.

### Runtime, latency and resources

Execution host: Python **3.13.5**, Linux x86_64, reported **5 CPUs**, Torch `2.10.0+cpu`, NumPy `2.3.5` with AVX2 capability. CUDA device execution was unavailable; the semantic PMR path ran **scalar CPU Python**. Torch and AVX2 were not used for this symbolic semantic kernel; availability is not acceleration. The policy remains CUDA → Torch → AVX2 → CPU where a compatible native kernel exists.

- Mean inherited replay v0.65 wrapper execution: **25.52 ms/row** across the eight completed chunks. Mean of means weighted by counts; excludes receipt sealing/loading; these are local shared-environment readings.
- Matched 45-case constructed run: mean **72.48 ms** for the v0.64.1 call vs **84.38 ms** for the v0.65 call; median **42.13 ms** vs **72.47 ms**; median paired incremental **33.80 ms**. The mean is distorted by a long-tail outlier. The median shows substantial additional cost, exceeding the aspirational 10–25% overhead allowance. These measurements are not an LLM comparison or a controlled cross-hardware throughput result.
- Largest peak RSS among individual successful replay workers: **1,100,448 KiB** (whole process, not model-only incremental memory). The brief 3-worker memory failure is separately disclosed.

## Authenticated research receipts and reproducibility

The release includes original plaintext result summaries and row records plus **5,765 independently sealed per-evaluation receipts**, grouped as 5,688 replay rows, 45 constructed cases and 32 local assertions. `receipts_v65.py` uses AES-256-GCM with domain-separated AAD, chained record digests, and a separately keyed HMAC of the final manifest. The receipt verifier checks every decrypted record against its plaintext source and fails on wrong key, missing rows, changed order or altered data. The 32-byte verification secret is supplied **separately from the distributable ZIP**. As in the parent research, symmetric authentication proves validity for holders of the key, **not third-party authorship, public signatures or semantic truth**. Keys and original ancestor archives are never included in the public v0.65 delta.

Run from the fully restored parent hierarchy (see `README_DELTA.md`):

```sh
python v65/test_v65.py
python v65/constructed_benchmark_v65.py
python v65/replay_v65.py --offset 0 --limit 400
python v65/assemble_v65.py  # only after all eight documented chunks exist
python v65/receipts_v65.py verify --key-file /private/RHEA_v65_Receipt_Key.bin
python v65/cli_v65.py --demo
```

Each benchmark script boots the inherited interpreter via the preserved v0.56 bootstrap; direct import of isolated native PMR components before that bootstrap is unsupported. The parent delta, frozen model, and original parent receipt keys must be present to execute reproduction from source. All such dependencies are **immutable** relative to this increment, not redistributed.

## Limitations, decision and next experiment

Retain this bounded v0.65 source-local-learning candidate as an **experimental add-on**, preserving v0.64.1 intact as the comparator. The release demonstrates executable native PMR-mediated induction/application decisions, evidence-bound lexical storage, conservative persistent conflict/revocation, and successful regression gating. It does not establish unrestricted semantic induction, compositional meaning from unfamiliar prose, autonomous goal generation, universal learning, human-parity reasoning, or parity with current large language models. Repeated controls and human/assistant-written definitions may substantially overstate external generalization. The encrypted SQLite chain is not independently anchored against deletion of an entire tail; two writers are not yet validated under concurrent update stress. Source inference and factual correctness remain dependent on the inherited engine's known errors.

**Next target:** v0.66 native recursive multi-example argument induction and cross-domain held-out semantic transfer. Freeze genuinely unfamiliar, externally authored question-answer pairs **before** implementation; compare learned-role induction, fixed layouts, native PMR option selection, and independent transformer comparators on correct supported answers, false admissions, abstention, citations, cross-session revision, median/p95 latency, memory, and cost. No broad promotion without improvement on that frozen set and no regression on protected inherited controls. Preserve separate mathematical authority for decision planning and factual emission.

*We don't fight entropy. We shape it.*
