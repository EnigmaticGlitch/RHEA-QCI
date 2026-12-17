# Frozen SmolLM2-135M-Instruct, CPU results

All 30 cache layers were packed before any question. Each of 24 documents was queried three times, yielding 72 predictions per policy. Mean logical stored prefix payload fell from 4,640,640 to 1,740,120 bytes for each compressed policy (62.5%). Restoration was dense for every read.

| Policy | Correct / 72 | Mean answer NLL in nats | Median question read, ms |
|---|---:|---:|---:|
| Full FP32 | 46 | 0.998 | 96.5 |
| Fixed | 37 | 1.404 | 109.3 |
| Error | 42 | 1.302 | 108.0 |
| Document attention | 41 | 1.346 | 107.1 |
| RHEA | 39 | 1.251 | 107.8 |
| RHEA × document attention | 41 | 1.313 | 110.0 |

Compared with fixed spacing, RHEA lowered mean loss by 0.153 nats (document-level paired bootstrap 95% interval for the reduction 0.018–0.298). Multiplying attention by RHEA risk lowered loss by 0.034 relative to attention alone (0.007–0.067), with identical totals correct. RHEA's comparison with error alone was inconclusive on loss, and error alone had the most correct predictions under compression. Intervals are exploratory, unadjusted for multiple comparisons. The data cover one model and one short synthetic task. Question-independent retention and cache reuse worked; process-level memory savings, faster inference, and a general quality advantage remain open.
