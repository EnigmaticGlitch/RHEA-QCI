# RHEA-QCI v0.65 — Learning With Evidence, Without Sacrificing Decision Integrity

**Zadien Labs | Research progress | December 13, 2026**

RHEA-QCI has gained a bounded but executable new ability: it can accept an explicitly stated, document-local word relationship, apply that relationship in a later question, support its answer from the original source, and retain the relationship between sessions in an encrypted workspace. It also records corrections and contradictions. Native RHEA-UCM/PMR remains responsible for authorizing the investigation, while the inherited factual gate separately authorizes every emitted answer.

This is experimental native dynamical computation, not a claim that RHEA has independently learned all natural language or replaced LLMs.

## From selecting investigations to preserving learned meanings

The previous v0.64.1 candidate demonstrated native PMR choosing which among four semantic investigations should run. It preserved the distinction between permission to investigate and permission to assert. The new v0.65 extension adds the next loop:

**Observe → Verify teaching evidence → Decide whether to learn → Encrypt memory → Reuse with provenance → Recheck factual authority → Correct or abstain.**

In a representative demonstration, the source stated that the amber bridge was *inspected* on February 4, 1962. A second statement explicitly said that, **for that record**, *checked* means *inspected*. The older RHEA runtime abstained when asked when the bridge was *checked*. The experimental extension returned **February 4, 1962**, citing the original source, after a new factual proof was admitted through native PMR. The same narrow relationship worked after reopening its encrypted database. An explicit withdrawal then disabled it, including if the stale definition was replayed.

The relationship was directly supplied by the source. RHEA did not infer that equivalence independently from unrestricted prose. No pretrained transformer, external semantic parser, embedding model or online inference service was used in the executing reasoning path.

## Measured results

| Test | Earlier v0.64.1 | v0.65 |
|:--|--:|--:|
| Frozen inherited decisions correct, 5,688 rows | 4,608 | **4,608** |
| Changed inherited outputs | — | **0** |
| New explicitly taught constructed cases correct, 45 rows | 25 | **45** |
| Answerable constructed cases | 0/20 | **20/20** |
| Negative constructed cases rejected | 25/25 | **25/25** |
| Local functional/integrity assertions | — | **32/32** |
| Newly authenticated evaluation receipts | — | **5,765** |

There were **20 additional correct constructed decisions**, no previously correct decisions lost, and no newly wrong answers in those fixtures. The constructed evaluation was developed from *exposed* prior research cases: it is not blind independent evidence of broad language understanding. The inherited replay overlaps previous benchmarks, and it demonstrates preservation rather than new skill on unseen prose. Six inherited unsupported emissions and three incorrect nonempty positive emissions remain in that replay. None is being concealed or presented as fixed.

The original v0.64.1 parent receipts (11,519 across research runs) were independently reauthenticated in the working copy. The new 5,765 evaluation receipts use AES-256-GCM and a separate verification key, not distributed with the research delta. Source/definition data are encrypted in the local epistemic workspace. A later contradictory definition is remembered and the mapping is conservatively withheld. This is security-oriented behavior, not a security certification.

## What was built

A new `v65` research layer was added without overwriting any frozen ancestor module. It contains the native-learning probe, an encrypted event workspace, offline Level 0 JSONL CLI, explicit synonym and negative fixtures, full replay harness, functional tests, raw benchmark outputs, a receipt authenticator and a checksum-protected release manifest. The controller has no external tool execution and does not create arbitrary goals. It can answer, request evidence and revoke stale support within the inherited controller policy; its lexical events survive sessions, while its controller's full decision history is not yet persisted.

## Research boundaries and next direction

The runtime executed on **scalar CPU**; no CUDA accelerator was available, and neither Torch nor AVX2 accelerated this symbolic PMR path. On the 45 constructed cases, measured median latency rose from **42.13 ms** for the parent to **72.47 ms** for the extension. Optimizing this overhead matters. A memory-constrained attempt to parallelize replay was terminated by the host; the affected ranges were rerun sequentially and verified. The available benchmark is not a comparison with deployed LLMs.

The highest-priority obstacle is still forming meaning from genuinely unfamiliar prose. RHEA currently knows how to decide which bounded investigation to perform, but it cannot yet independently derive general role/predicate mappings from unknown language without supplied labels or rules. The next experiment will freeze an externally authored evaluation and test multi-example, recursively composed semantic induction without sacrificing the original evidence gate.

**Status: successful bounded v0.65 research increment; general LLM competition and autonomous linguistic intelligence remain unproven.**

*We don't fight entropy. We shape it.*
