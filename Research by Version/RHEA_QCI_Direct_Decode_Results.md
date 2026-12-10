# RHEA-QCI direct INT8 decode at longer contexts

SmolLM2-135M-Instruct · AMD EPYC 9V74 · FP32 model · two Torch threads

Each row compares two ways of decoding exactly the same quantized prefix. Dense restores it once to FP32. Direct contracts the INT8 codes with the queries and attention weights as each token is decoded. All 30 transformer layers use the selected path.

| Layout | Prefix tokens | Dense ms/token | Direct ms/token | Dense live prefix MiB | Direct live prefix MiB | Dense ready RSS MiB | Direct ready RSS MiB |
|---|---:|---:|---:|---:|---:|---:|---:|
| planned | 512 | 65.2 | 66.6 | 22.50 | 5.64 | 864.9 | 859.9 |
| planned | 1024 | 74.6 | 76.7 | 45.00 | 11.28 | 898.0 | 889.7 |
| planned | 2048 | 79.9 | 95.1 | 90.00 | 22.56 | 970.9 | 979.0 |
| channel | 512 | 63.2 | 64.2 | 22.50 | 5.64 | 859.7 | 860.2 |
| channel | 1024 | 71.5 | 66.8 | 45.00 | 11.28 | 896.7 | 901.6 |
| channel | 2048 | 90.7 | 69.7 | 90.00 | 22.56 | 956.6 | 982.6 |

| Layout | Prefix tokens | Dense CPU s / 16 | Direct CPU s / 16 | Dense end-to-end s | Direct end-to-end s | Dense mean NLL | Direct mean NLL | Top-1 disagreements / 32 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| planned | 512 | 2.01 | 2.06 | 2.25 | 2.08 | 3.377754 | 3.377753 | 0 |
| planned | 1024 | 2.29 | 2.36 | 3.44 | 3.28 | 3.352554 | 3.352555 | 0 |
| planned | 2048 | 2.48 | 2.96 | 6.22 | 6.49 | 3.376311 | 3.376312 | 0 |
| channel | 512 | 1.94 | 1.97 | 2.17 | 2.17 | 3.382900 | 3.382900 | 0 |
| channel | 1024 | 2.18 | 2.06 | 3.27 | 3.21 | 3.352898 | 3.352898 | 0 |
| channel | 2048 | 2.80 | 2.14 | 6.54 | 6.08 | 3.377502 | 3.377503 | 0 |

Maximum absolute per-target NLL difference across all execution-path pairs was 1.71661e-05 nats. Maximum absolute difference among sampled logits was 3.29018e-05. The 16 FP32 tail appends used 0.703 MiB in both paths.

Two composite prose streams, 16 teacher-forced tokens per stream, three context lengths. The same targets recur across lengths. The 2,048-token tests use eight times the preceding study’s nominal context. These measurements characterize this CPU implementation. Memory savings refer to the live prefix tensor payload. Ready RSS includes model weights and allocator state. End-to-end includes prefill and packing. No power or GPU measurements were available. See README.md and the per-worker JSON files for methodology, code and raw records.
