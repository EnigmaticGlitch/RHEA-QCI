# RHEA predictive memory: accuracy, latency and auditability

The original in-layer RHEA regulator was slower and slightly less accurate on prose. Combining a small ordinary transformer with training-only symbolic memory changed the result. Fixed fusion improved exact next-byte accuracy on all four excerpts. The adaptive RHEA reseal improved probability estimates over fixed fusion on the two Carroll excerpts. Fixed fusion delivered higher exact accuracy on every excerpt.

| 15,072 scored bytes per excerpt | Plain, 65k | Plain, 149k | Matrix alone | Fixed fusion | Reseal fusion |
|---|---:|---:|---:|---:|---:|
| Alice | 41.04% | 48.51% | 59.55% | 59.25% | 58.87% |
| Looking Glass | 39.17% | 45.28% | 56.31% | 55.89% | 55.62% |
| Sherlock Holmes | 34.70% | 39.02% | 45.89% | 46.54% | 45.51% |
| Treasure Island | 35.84% | 41.15% | 47.33% | 47.88% | 47.20% |

### Lower loss indicates better assigned probabilities

| Excerpt | Plain 65k | Plain 149k | Matrix | Fixed | Bayesian | Bayesian with reseal | Always contract |
|---|---:|---:|---:|---:|---:|---:|---:|
| Alice | 2.0655 | 1.8028 | 1.5284 | 1.5102 | 1.4740 | 1.4512 | 1.4697 |
| Looking Glass | 2.1460 | 1.9388 | 1.7252 | 1.6170 | 1.6031 | 1.5801 | 1.5849 |
| Sherlock Holmes | 2.2776 | 2.1309 | 2.2362 | 1.9234 | 1.9711 | 1.9506 | 1.9096 |
| Treasure Island | 2.2526 | 2.0965 | 2.2152 | 1.9086 | 1.9436 | 1.9237 | 1.8914 |

The first three books informed the design review. The reseal settings were frozen before scoring Treasure Island. The wider plain model is an additional comparison fitted after the candidate evaluation. Both neural controls used 750 updates on identical training windows and AdamW settings. The memory observed every transition in the same training partition once. This equalizes source text, while giving the hybrid an extra estimator and training pass. The original paired backbone and hybrid share identical neural weights. Four fiction excerpts and a single training seed per prose backbone limit generalization. They measure spelling and local sequence prediction, with no direct test of reasoning or factual accuracy.

### Architecture and attribution

The sparse matrix contains 61,547 byte-suffix rows and 114,425 observed transitions. Contexts of length zero through five predict the next byte. A row with N observations and D distinct continuations contributes counts divided by N+D and passes D/(N+D) of its weight to shorter contexts. The recursion starts from a uniform byte prior. The memory is static after fitting. Retained inference state has no test-set count updates.

Let m and n denote the memory and neural distributions. The prediction is p = wm + (1−w)n. Fixed PMR fusion uses w = 0.5. In the adaptive arm, observing byte y gives u = w m(y) / p(y). If normalized matrix entropy changes by more than 0.12 and u is below 0.35, the controller sets u ← 0.5 + 0.5(u−0.5). The next weight is 0.025 + 0.95u. The plain Bayesian control omits the event. The constant-contraction control applies that contraction after every observation. Weights reset to 0.5 at each 48-byte block. Distinct primary mechanisms and adaptations are documented in SOURCES.md.

The matrix alone had the highest top-1 accuracy on Alice and Looking-Glass. Fixed fusion had the highest on Holmes and Treasure Island among these listed policies. The older regulated backbone also benefited from memory, but had higher loss than the ordinary backbone at each corresponding fusion policy on all four excerpts. Full results for both are in results.json. There is no need to invent a tensor type to obtain the measured gain.

### Accuracy budget and resource cost

The fixed-fusion learned artifacts total 592,828 bytes (270,724 neural checkpoint and 322,104 compressed matrix). The 149,376-parameter competitor checkpoint is 605,462 bytes. These are serialized sizes. Runtime, source code, audit records, reference model copies bundled for research, and working memory are additional.

| Mode | Median wall ms/byte | Window p95 ms/byte | Total time vs plain | Bootstrap interval for ratio |
|---|---:|---:|---:|---:|
| plain | 0.249 | 0.291 | 1.000× | 1.000–1.000× |
| fixed | 0.293 | 0.337 | 1.164× | 1.131–1.196× |
| reseal | 0.294 | 0.337 | 1.166× | 1.135–1.195× |

The paired test includes replay commitment, encryption and durable receipt write for both hybrid policies. Each of the 64 measured windows includes 48 incremental inference calls. The interval resamples windows, measuring uncertainty for this host run. In a separate full-detail trace test, median latency was 0.309 and 0.373 ms/byte in two passes, versus 0.249 and 0.245 for plain. The 25% allowance held for compact receipts in the paired run; detailed tracing exceeded it in one of the two passes. Separate-process Linux peak RSS was approximately 208 MiB plain and 212 MiB hybrid. No GPU, power or service-load measurement was made.

### Security and audit evidence

The staged tests rejected a wrong public-key fingerprint, altered signed manifest, changed neural weights, modified transition memory, and altered native reader. Modified AES-GCM records and incorrect trace keys failed authentication. The intact compact receipt and full trace replayed. Modifying an input changed the commitment. Across 288 streaming positions, numerical comparison with the independent batch scoring path had zero top-byte disagreements and a maximum probability difference of 4.17 × 10⁻⁷ or less. The native and portable readers matched the reference matrix to measured zero error. See verification.json.

The signed manifest authenticates named release assets under the pinned development key. A comparable plain model can use these protections; the plain benchmark also used the integrity-checked loader. The specific interpretability gain is that memory addresses, evidence probabilities, weights and corrective events are recoverable per byte. The neural component remains opaque. The benchmark does not rank security against any commercial LLM service.

### Release decision

Use fixed fusion on the plain backbone for the next accuracy-focused release candidate. Keep reseal and constant contraction as selectable experimental policies. To test whether adaptive control contributes beyond ordinary memory, freeze one setting and compare it with fixed fusion on whole unseen books, independent genres, structured recall, and a task with audited factual answers. Publish regulator wins separately from the overall memory gain.

The kit includes source coverage, benchmark scripts, raw measurements, models, the transition matrix, and replay instructions.
