# RHEA-QCI v0.62 research delta

**Status: frozen experimental candidate; failed promotion.** Do not replace the active baseline with this delta. The earlier v0.61 experiment remains the immediate comparison checkpoint; v0.56 is the selected earlier research baseline. No upstream source repository was changed.

## Required parent archives

Restore these exact saved archives using the original hierarchy. The v0.56 package contains v0.55, which contains its own ancestry. v0.59 contains the v0.58 modules. Place v57/, v58/, v59/, v60/, v61/ and this v62/ beside v56/; use `unpack_parent.py` from v0.56 to install v55/. Verify collisions, only permit identical duplicates, keep the original archives unchanged. Root manifests for different version archives belong in separate metadata directories. Never overwrite a different file with the same name.

| Archive | SHA-256 |
|---|---|
| RHEA_Native_Atomic_Event_Formation_v0.56(4).zip | c7ad9415b64d2c7d730d4b7dc95750f91a9dd8891c6888a6883eca429611e227 |
| RHEA_Native_Authority_State_Differentiation_v0.57_DELTA.zip | bd3fcb582ca61bb97f32cdbdac3106fdd9625a5c4f849d14333df1e28566ed1e |
| RHEA_QCI_Native_Meaning_Construction_v0.59_DELTA.zip | 46dda83d8da737fdcb8f8d3063350fd36eda9c5510c7cf2fa3fa2984734825a4 |
| RHEA_QCI_Native_Proposition_Referent_Identity_v0.60_DELTA.zip | 75c6ab737baf260cef5a7aa43e83241175a03217dd93e5c8aa4debd125847c03 |
| RHEA_QCI_Native_Referential_Hypotheses_Level0_v0.61_DELTA.zip | 48994371ff6ab4da9a7e7d42520ac6d1c48c696d6ca90f606c9ad7d71a269bfb |

Python 3.12.16 with the recovered runtime dependencies, `cryptography`, NumPy and the system `patch` executable was used. The runtime must be restored via the inherited bootstrap; directly importing the new parser in isolation will not reconstruct native PMR. Place separately delivered `RHEA_v62_Receipt_Key.bin` in the parent directory with private file permissions (0600 on POSIX). Previous receipt keys remain separate and unchanged. The key is not included in this archive.

## Verify existing evidence

From the restored hierarchy parent:

```sh
python v62/verify_v62.py
```

This verifies the frozen code, model, exact per-run receipts, parent replay and recorded controller/integrity bundle without rerunning inference. `verification_v62.json` is a derived output and may be re-created. The package root `SHA256SUMS.txt` verifies archive member byte integrity (exclude the checksum file itself). It is not a public-key signature. The older v0.61 verifier can separately authenticate its archived receipts using its matching key.

## Run the experimental controller

```sh
python v62/cli_v62.py --demo
```

Or pipe one JSON object per line with `sentences` and `question`. The responder emits authorized date/citation outputs or bounded actions; it requires the authenticated model and the original runtime. It does not execute external commands. The demo is constructed development, not evidence of unfamiliar prose generalization.

## Replay without overwriting archived raw records

```sh
python v62/evaluate_v62.py --mode development --run reproduce_development_01 --compare
python v62/evaluate_v62.py --mode audit --run reproduce_audit_01 --compare
python v62/evaluate_v62.py --mode regression --run reproduce_regression_01
python v62/evaluate_v62.py --mode legacy --run reproduce_legacy_01
python v62/evaluate_v62.py --mode prospective --run reproduce_prospective_01
```

`--start` and `--stop` may bound a replay. A unique new run name is required. A replay of prospective data is a reproducibility test, no longer a fresh holdout. The bundled verifier accepts the original archived run layout; keep reproductions in a separate working copy. For model fitting or integrity/controller re-execution, use a separate copied research directory: the archived selected model files are deliberately immutable, and `integrity_controller_v62.py` creates derived diagnostics and a separate test model. Do not refit against the prospective cases.

## Preservation and limitations

`development_history/` contains source/model snapshots for the initial, context, review and final-development pilot runs. All reported code hashes were checked. The earlier complete regression review is a superseded pilot, not counted twice in final results. The final selected *method* is the complete typed matcher; the complete integrated candidate failed promotion. The final fresh natural-prose evaluation is now exposed, and must not be called independent in a later development run. The controller journal is local and cannot prevent wholesale store rollback absent an externally pinned head.

All plaintext fixtures and records are retained for audit. The selected model and recorded decisions also have native authenticated encrypted counterparts. Public reports can be shared independently of the private receipt key. Recover the original versions rather than embedding their source trees repeatedly into this delta.
