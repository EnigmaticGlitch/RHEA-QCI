# RHEA-QCI v0.65.0 research delta — restore, verify, run

This is a **delta**, not a standalone copy of the RHEA interpreter. It requires the exact v0.64.1 parent hierarchy and its earlier immutable v0.55–v0.63 dependencies. Do not unpack this ZIP over an existing development checkout or release branch. Use a new scratch directory. Frozen upstream is not modified. The archive intentionally contains **no secret keys, no original ancestor archives**.

## Restore the original dependency hierarchy

Verify and extract the user's archived RHEA releases into a scratch directory in ancestor order:

1. `RHEA_Native_Atomic_Event_Formation_v0.56(4).zip` (contains v0.55 parent archive)
2. `RHEA_Native_Authority_State_Differentiation_v0.57_DELTA.zip`
3. `RHEA_QCI_Native_Meaning_Construction_v0.59_DELTA.zip` (includes the v0.58 implementation)
4. `RHEA_QCI_Native_Proposition_Referent_Identity_v0.60_DELTA.zip`
5. `RHEA_QCI_Native_Referential_Hypotheses_Level0_v0.61_DELTA.zip`
6. `RHEA_QCI_Native_Semantic_Structure_Induction_v0.62_DELTA.zip`
7. `RHEA_QCI_Native_Recursive_Claim_Local_Authority_v0.63_DELTA.zip`
8. `RHEA_QCI_Native_Recursive_Argument_Decision_v0.64.1_DELTA.zip`

Preserve all versioned manifests/checksums. The original v0.64 README documents restoration and its verification commands; its `MANIFEST_v64.json` pins source/model hashes. The v0.65 package is intended to add its `v65/` directory beside `v64/`, not overwrite parent files. Exact original parent receipt/model keys (`RHEA_v62`, `RHEA_v63`, `RHEA_v64`) are required for parent verification; keep them **outside** this ZIP with file protections. The v0.65 evaluation receipt key is a **different** secret.

## Requirements and bootstrap

Python with `cryptography` and inherited RHEA dependencies (NumPy and original interpreter files). Verified in this work on Python 3.13.5 Linux x86_64, plus parent v0.64.1 verification. Windows, CUDA or PyTorch execution of the new semantic kernel have **not** been separately validated. The extension uses the original `audit_v56` bootstrap; do not import `rhea_ucm` components directly outside it.

From the restored hierarchy root:

```sh
python v64/verify_v64.py
python v65/test_v65.py
python v65/constructed_benchmark_v65.py
python v65/cli_v65.py --demo
python v65/receipts_v65.py verify --key-file /secure/RHEA_v65_Receipt_Key.bin
```

Each test executes against **the actual parent v0.64.1**; no standalone regex-answer stub is included. By default, test and constructed benchmark reruns write `v65/reproduction_*_results_v65.json`, leaving frozen distribution outputs untouched so the archived receipt hashes remain verifiable.

## Offline persistent CLI

Create a new **separate** 32-byte workspace key (protect, back up securely, never commit) and use an encrypted workspace with an exact document scope:

```sh
python v65/cli_v65.py --init-key --key-file /secure/rhea_doc01.key
printf '%s\n' '{"sentences":["The amber bridge was inspected February 4, 1962.","For this record, \"checked\" means \"inspected\"."],"question":"When was the amber bridge checked?"}' | python v65/cli_v65.py --db /secure/doc01.sqlite --key-file /secure/rhea_doc01.key --scope document-01
```

The CLI accepts JSONL `{sentences, question, budget?, goal?}`; only `goal=grounded_question` is allowed, maximum 128 turns, 60,000 input bytes per line, max budget 4. It does not run network commands, code or arbitrary tools. Reopening the same encrypted DB and scope with the same key preserves taught lexical evidence. The separate controller's in-process active history and entropy baseline do not persist. For removal of old definitions, follow the exact explicit revocation grammar in the technical report. Contradictions fail closed and require a fresh audited scope to resolve. **Do not reuse a scope name for unrelated documents.**

## Reproduce exact inherited replay

All 12 archived comparison sets are present in the inherited hierarchy. Run the eight bounded commands sequentially in a scratch copy to avoid exhausting memory (three parallel workers were OOM-terminated during development):

```sh
python v65/replay_v65.py --offset 0 --limit 400
python v65/replay_v65.py --offset 400 --limit 800
python v65/replay_v65.py --offset 1200 --limit 800
python v65/replay_v65.py --offset 2000 --limit 800
python v65/replay_v65.py --offset 2800 --limit 800
python v65/replay_v65.py --offset 3600 --limit 800
python v65/replay_v65.py --offset 4400 --limit 800
python v65/replay_v65.py --offset 5200 --limit 488
python v65/assemble_v65.py
```

`assemble_v65.py` validates the complete, nonoverlapping case set, identical archived answer/citation, correct total and SHA-256. Re-running overwrites only new `v65/` scratch outputs, not parent research runs. Reexecution timing depends on host load and may differ.

## Verify encryption receipts

Use the separately supplied `RHEA_v65_Receipt_Key.bin`. The CLI `receipts_v65.py verify` reads `receipt_manifest_v65.json`, `decision_receipts_v65.sealed.jsonl` and the three public raw result files, and decrypts/authenticates all **5,765** records. `create` reseals receipts with fresh random nonces and updates its manifest: do this **only in a scratch copy**, never when validating the frozen distribution. A key alone does not constitute public-key authorship proof; do not share it with the public report.

Run `sha256sum -c SHA256SUMS_v65.txt` before executing any script that rewrites v65 outputs. `MANIFEST_v65.json` records parent model ID, evaluation scope, result hashes and caveats. The seal key is intentionally not listed among distributable contents.

## Package status

v0.65 is a bounded, conservative **research extension**, not a general autonomous AI or broad LLM competitor. Positive improvement is measured only under explicitly taught, development-visible lexical definitions. No upstream repository, canonical RHEA-UCM equation, or original parent model was altered. See `REPORT_v65.md` for limitations, actual metrics, security caveats and follow-on experiments.
