# ZADIEN LABS | Technical benchmark
## Frozen referential reconciliation: expanded natural-prose evaluation
18 December 2026

### Method
Reconstructed the historical strict role containment, contextual coverage (0.5 threshold), lexical agreement and three referential override rules from the previous source. Predictions are recomputed without cached decisions. The lexical control uses set cosine over tokenized question and sentence. Candidate scoring uses partial role cosine multiplied by context coverage. The implementation is a heuristic diagnostic, not a full implementation of canonical equations 36, 37 and 40. Source was hashed before evaluation fixture construction. No upstream files changed.

Additional fixtures were derived from holdout_pool_v51_all.json. Historical IDs and exact normalized joined historical passages were excluded. Duplicate IDs were excluded. Sentence boundaries use a punctuation regex; gold sentence indices require an exact annotated answer span at its supplied offset wholly contained in the sentence. Answerable cases lacking a mapped span were excluded. Gold labels are dataset annotations, not independently human-adjudicated. Exact normalized matching does not exclude all near duplicates. Prior project exposure to the pool is possible.

### Results
| Metric | Historical | Additional |
|---|---:|---:|
| Answerable |203|5882|
| Unanswerable |0|5945|
| Lexical correct |159|4649|
| Combined correct |161|4649|
| Selected answerable |16|436|
| Correct selected |16|398|
| Selected unanswerable |0|400|

Combined retrieval uses lexical fallback whenever association abstains; therefore all 5945 negative cases receive a candidate. This is not a factual answer authority evaluation. Runtime 6.101594383 seconds; peak RSS 132384 KiB; CPU. Runtime includes fixture reading and prediction, excludes encryption and fixture construction. AES-256-GCM audit uses a fresh key and 12-byte nonce, AAD RHEA-independent; authenticated decryption verified against raw JSON. Key excluded from archive. Plaintext results and public fixtures are intentionally included for reproducibility.

### Reproduction
Run python run.py with Python 3 and cryptography installed. It reads historical.json and holdout.json and generates results.json and audit.bin plus a separate key in the parent directory. Timing and ciphertext vary. SHA256SUMS.txt records packaged file hashes. No CUDA needed for this scalar Python diagnostic.

### Limitations and next target
No independent human label verification, full PMR integration, canonical recursive glyph consolidation, corrected-cache integration, or full inherited architecture regression was performed. No claim of autonomous semantic learning or production readiness is supported. The historical rule choices were tuned on the historical cases. The expanded result shows no net retrieval gain. Next: inspect unsupported selections and paired gains/losses, develop relation-aware evidence authority, freeze and test on genuinely new sources.