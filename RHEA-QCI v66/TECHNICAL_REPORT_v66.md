# RHEA-QCI v0.66: Native Code Optimization and Compositional Semantic Generalization

**Zadien Labs - Paul M. Roe research program**  
**Research date: December 13, 2026**  
**Disposition: accept as a bounded experimental candidate for continued development, not a general-purpose semantic release.**

## Executive technical result

A separate v0.66 research delta was implemented against the archived v0.65.1 RHEA-QCI runtime. It accelerates selected pure native semantic operations while preserving the original PMR authority path; it also adds supervised, contrast-constrained compositional transfer for two complete nominal-event frames. The new branch was not used to rewrite the RHEA interpreter, trust thresholds, canonical equations, SRE mathematics, or prior runtime. The results are bounded and independently verifiable using the archived code, model and receipts.

| Evaluation | Parent | v0.66 experimental | Interpretation |
|---|---:|---:|---|
| Inherited exact replay (5,688 rows) | 4,608 correct | 4,608 correct | All 5,688 answers **and citations** identical |
| New synthetic evaluation (200 frozen rows) | 168 correct | 200 correct | 32 additional cited nominal-event answers |
| New held-out nominal-event positives (32) | 0 | 32 | Unseen names and dates with **trained** predicate relations |
| Frozen adversarial/unknown negatives (168) | 168 rejected | 168 rejected | No erroneous new emissions on these constructed cases |
| Same-process warm ABBA mean latency (ms) | 36.1599 | 23.9786 | 33.687% lower in selected 320 timed executions |
| Governed inherited replay observed mean latency (ms) | Not rerun alongside final candidate | 18.6027 | Not a randomized parent-vs-candidate estimate |
| Semantic and integrity checks | - | 41 / 41 | Includes 240 differential binder calls |
| Authenticated final encrypted decisions | - | 5,688 / 5,688 | Same exact final decision-code SHA across every record |
| Authenticated resource journal entries | - | 14 / 14 | Sequential memory-governed segments |
| Peak observed replay worker resident memory | - | 1,062.78 MiB | Whole worker process, not incremental model memory |

The 5,688-row inherited benchmark still includes **six unsupported negative emissions and three wrong nonempty positive emissions** from historical releases. No new error was introduced in the exact replay, but no old error was repaired there either. The 5,688 rows include repeated case identities across archived suites and cannot be treated as 5,688 independent random questions.

## 1. Research question and continuity

The v0.64.1 baseline selected investigations by native PMR; v0.65.0 introduced evidence-scoped lexical learning and encrypted epistemic workspaces; v0.65.1 added Linux resource containment with an experimental SRE diagnostic path. Performance had become a practical development constraint, and uncontrolled parallel replay had previously exhausted the 4 GiB container cap. v0.66 tests two distinct hypotheses:

1. Do ordinary bounded code optimizations reduce inference latency **without changing** selected RHEA decisions, citations or proof authority?
2. Can native supervised induction transfer complete semantic relations to unseen entity/date combinations **without admitting unsupported assertions**?

The original `v65_1/probe_v651.answer` is always executed first. The v0.66 composition branch is eligible only when the parent abstains in the specific `NO_REPRESENTATION` state, without an active learned-lexical response or external prompt. Previously answered source/question pairs are not reinterpreted by the new module. All new candidate answers must pass the original PMR planner and a separate unchanged native factual gate, each with exact matching nonempty roots.

## 2. Ordinary code optimization

`code_optimization_v66.py` wraps four previously implemented pure functions with bounded `functools.lru_cache`: `typed_structure_v62._slot_valid` (capacity 4,096), `native_meaning_graph_v58.normal` (4,096), `morphset` (2,048) and `nominal` (2,048). A binder precheck rejects impossible leading literal patterns by using the inherited tokenization semantics; every remaining case is delegated to the original binder. The wrapper is optional, reversible and does not cache mutable PMR contexts, model admissions, resource decisions or cryptographic key material.

Caches are explicitly cleared in `probe_v66.answer()` after every request, including errors; this bounds retention and rules out source-fragment leakage **through these caches across requests**. It is not a proof of zeroization of arbitrary Python allocations. A 240-call seeded differential test against the original binder, including partial matches, had exact result/exception parity. Every recorded inherited answer/citation remained unchanged under the optimized runtime.

### Controlled timing methodology

A same-process, warm-interpreter test examined 80 inherited questions (mixed regression, legacy, fresh prose and controls), in four complete balanced ABBA phases (`baseline`, `optimized`, `optimized`, `baseline`). Each phase randomized the case order with a reproducible seed. Inference timing excluded bootstrap/model load and receipt sealing. Across 160 timings per configuration:

| Statistic | Baseline | Optimized |
|---|---:|---:|
| Mean | 36.1599 ms | 23.9786 ms |
| Median | 29.0791 ms | 24.9219 ms |
| p95 | 89.0674 ms | 51.3157 ms |
| Exact output mismatches | - | 0 |

The mean reduction is `100*(1 - 23.9786 / 36.1599) = 33.687%`. This is a selected local CPU experiment with shared process state, not a demonstrated production-wide or GPU improvement. CPU/NUMA background load, garbage collection and benchmark workload distribution may influence these measurements. The full governed replay averaged 18.6027 ms (median 9.7002 ms) but was not paired against a concurrent original branch under randomized load; it must not be used to extrapolate an additional causal speedup.

## 3. Native compositional semantic induction

The learning target was a complete nominal event, not a free-form substring. The supervised examples label exact byte/character spans of source predicate, patient and date, and of question predicate and patient. Two layouts are induced:

- `The {nominal predicate} of {entity} took place on {date}.`
- `On {date}, the {nominal predicate} of {entity} occurred.`

The training set has 16 research-authored role-span examples, two varying entity/date witnesses per predicate pair in each layout. Four learned nominal-to-finite mappings were explicitly supported: `inspection -> inspected`, `restoration -> restored`, `certification -> certified`, and `activation -> activated`. The held-out tests used distinct names/dates but **not unseen predicate meanings**. Learned pattern representations include source/question role patterns, complete predicate mappings, IDs, exact support hashes, source hashes and native PMR roots; the full model has a deterministic content identity and an authenticated encrypted copy.

Formally, for a candidate mapping `L(n)=v`, new evidence can be considered only if at least two independently varied grounded examples support the *same* relation and the complete source/question role patterns were admitted. At inference an eligible tuple

`(source-span, patient-identity, nominal-predicate, finite-predicate, date-span, rule-id)`

must be unique, scope-safe, assertion-bearing and exact-span grounded. The code rejects multiple candidate interpretations, quoted/nonassertive evidence, ambiguity, unsupported/unknown predicates, missing precise dates and suspicious correction contexts. A learned mapping proposes **a hypothesis**, never immediate factual output. The unchanged native planner authorizes investigating it; then the original native factual gate must authorize the exact date and citation and produce equivalent nonempty local and parent roots.

The research intentionally does not apply unverified synonyms, distributional representations, pretrained transformers, external semantic parsers, embeddings or loose lexical substring retrieval. Its use of manually labeled examples and code-defined pattern families is disclosed. It is a useful new, bounded capacity, not proof of autonomous natural-language concept acquisition.

## 4. Frozen synthetic and adversarial evaluation

Four frozen JSON fixtures were SHA256-pinned *before fitting*: 16 supervised positive examples, 32 held-out nominal-event questions, 160 source/question confusable negatives, and eight negative controls involving a predicate absent from training. The development corpus is wholly researcher-constructed, not blind independently authored human prose.

The inherited parent accepted **0/32** positive held-out new nominal events and correctly abstained on **168/168** negatives. v0.66 accepted **32/32** positives, including an exact cited date, and again rejected **168/168** negatives. Total outcomes changed from 168/200 to 200/200; 32 positive improvements, zero formerly correct cases lost and zero newly incorrect nonempty emissions. Direct additional tests verified that unknown predicates, a quoted claim, contradictory dates, an explicitly withdrawn statement and reported/nonassertive evidence did not authorize new answers. Budget zero, planner veto and factual-gate veto also caused abstention.

This test demonstrates *combining trained relational frames with unseen proper names and dates*. It does not demonstrate novel predicate induction without labels, unrestricted compositional recursion, general open-domain comprehension, or statistical accuracy on public LLM benchmark sets. Previous fresh prose results are intentionally not relabeled as new, independent improvements.

## 5. Full inherited replay and host stability

The 5,688-row frozen archive from the v0.64.1 selected native research method was replayed by calling through v0.65.1 and then v0.66, using new ephemeral encrypted workspaces per case. Every row recorded original/new answer and citation, case/source/question SHA256, correctness against the inherited case label, execution time, model and exact three decision-module code SHA256 hashes. Each row was authenticated with a distinct context (`v66/replay/{index}`) and purpose (`semantic-audit`). The resource governor executed 14 one-at-a-time segments under the inherited cgroup memory admission policy and parent-death protection. The largest observed worker RSS was 1,062.78 MiB; no new OOM kill was recorded.

The release candidate underwent a first complete 5,688-row replay. Before packaging, a testability-related code change prompted a **second** complete replay against the frozen final three-module source hashes. During that second run one external tool session was interrupted after a valid 4,608-case checkpoint. The parent-death safeguard left no orphan worker. The governor strictly rejected uncommitted files as evidence, removed only their uncommitted segment outputs, resumed from the authenticated checkpoint and completed the remaining cases. The committed final record has 14 segments, **exactly 5,688** sealed decisions, **zero** output or citation changes, **zero** correct-decision losses and **zero** newly incorrect emissions. Previous research artifacts were not modified.

The inherited governor uses actual host/cgroup measurements for memory veto; RHEA System Runtime Relativity Eq. 21 remains a signed diagnostic with domain constraints. Neither a negative effective-time ratio nor unverified entropy/trust proxies can increase allowed memory. The v0.66 experiment does not newly establish prediction of resource exhaustion by canonical SRE equations 21-25. The tested host uses scalar CPU inference; CUDA and Torch semantic kernels were not exercised, and AVX2 vectorization of these native functions was not demonstrated. Windows host containment requires separate Job Object engineering and tests.

## 6. Verification, security and provenance

An offline verifier independently checks the original case order, frozen case/source/question hashes, model content and ciphertext authentication, retained code SHA256, exact prior answer/citation bytes, replay correctness labels, cryptographically sealed receipt plaintext for every case, and continuous authenticated resource-journal structure. All 5,688 records and all 14 journal entries passed. Altered ciphertext and wrong authentication context were rejected. Forty-one unit/integration checks passed, including 240 native binder differential calls, PMR/factual-gate veto tests and adversarial abstention. A separate create-only re-fit generated **byte-identical raw learned-model JSON** and a fresh authenticated ciphertext with a new key without modifying the delivered artifact.

The symmetric authentication makes keyed tampering detectable in these experiments; it is not an external signer or independent attestation of semantic correctness. Hashes alone cannot prevent a malicious person with the receipt key from replacing records, and the journal head needs external anchoring for anti-truncation protection. A raw research corpus and model are retained for reproducibility and are not encrypted at rest in the public ZIP; private 32-byte model and receipt verification keys are separate and must not be published. Source-fragment caches clear per request, but transient native interpreter memory is not guaranteed zeroized.

## 7. Failures, limitations and prioritized next study

1. **Semantic transfer remains template bounded.** Learned finite/nominal predicate correspondences were supported by manually labeled examples. No meaningful lift on externally authored, blind novel-prose questions was measured. A stronger next test must hold out predicates, syntax families, domains, authors and question forms, while deliberately testing role reversal, multi-clause dependencies, contradiction and unfamiliar nominalizations.
2. **Inherited errors remain.** The 4,608/5,688 replay count is identical to v0.65.1, and six unsupported negative answers and three wrong nonempty positive answers persist in historical fixtures. Compatibility is necessary, not sufficient for general quality.
3. **Speed results are local and workload dependent.** ABBA was a controlled warm CPU benchmark; there is no fresh matched transformer/LLM comparison or measured GPU performance. The full replay includes repeated archived cases and separate host conditions.
4. **Resource containment is Linux-specific.** The previous 4 GiB cgroup boundary was respected by this run, but Windows-native resource enforcement, CUDA resource admission and large-scale distributed replay are untested.
5. **Model growth and long-term memory are open.** The acquired model has a small, fixed grammar and manually labeled training set. Cross-session autonomous acquisition and goal generation are neither claimed nor demonstrated.

**Recommended v0.67:** native recursive predicate/argument abstraction with blind human-authored prose, held-out lexical families and independent domains. Freeze the datasets before training; compare unmodified v0.65.1, v0.66, explicit fixed grammar, learned native induction and a representative contemporary LLM baseline. Report positive coverage, unsupported emissions, citation validity, novelty transfer, abstention, memory and latency. Keep the exact original PMR authority gate and a no-loss regression criterion; decline promotion on a new false assertion or lost previously correct answer.

## 8. Reproduction and source-of-truth

The original `/v56` through `/v65_1` runtime must be restored using the existing parent research archives and private ancestor keys. The v0.66 package is a separate **delta**, not a standalone runtime or GitHub commit. See `v66/README_DELTA_v66.md` for commands and dependencies. Source fixtures, exact SHA freeze files, raw newly produced results, the optimizer, composition code, native model, authenticated ciphertext, the governed worker, the encrypted journal and release verifier are packaged together. A SHA256 manifest and a public progress report accompany the ZIP. Private encryption keys are provided separately; no upstream repository change was performed.

**Conclusion:** Standard bounded CPU optimization and narrowly demonstrated supervised compositional transfer can coexist with RHEA's unchanged native decision gate. In this experiment, new structured examples were answered correctly while the complete inherited 5,688-case answer/citation behavior remained unchanged. Broad semantic generalization remains a separate unproven research objective.
