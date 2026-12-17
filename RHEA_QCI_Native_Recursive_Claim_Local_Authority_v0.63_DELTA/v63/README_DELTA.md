# Native Recursive Claim-Local Authority and Semantic Dependency Formation v0.63

Research delta. The original frozen parent files and model are not modified. Read REPORT_v63.md and PUBLIC_PROGRESS_REPORT_v63.pdf. Run native bootstrap rather than importing parser modules alone.

## Restore exact hierarchy

Extract the following separately archived releases into one research parent directory. For repeated root metadata/checksum filenames, retain version-specific copies; do not overwrite different same-name ancestor artifacts. Verify archive SHA-256 values in MANIFEST_v63.json before extraction. The v0.56 kit contains v0.55; run its unpack_parent.py if needed. v0.59 includes v0.58. v0.62 authenticated model and sealed model file are required unchanged.

- RHEA_Native_Atomic_Event_Formation_v0.56(4).zip
- RHEA_Native_Authority_State_Differentiation_v0.57_DELTA.zip
- RHEA_QCI_Native_Meaning_Construction_v0.59_DELTA.zip
- RHEA_QCI_Native_Proposition_Referent_Identity_v0.60_DELTA.zip
- RHEA_QCI_Native_Referential_Hypotheses_Level0_v0.61_DELTA.zip
- RHEA_QCI_Native_Semantic_Structure_Induction_v0.62_DELTA.zip
- RHEA_QCI_Native_Recursive_Claim_Local_Authority_v0.63_DELTA.zip

Place RHEA_v62_Receipt_Key.bin and RHEA_v63_Receipt_Key.bin, delivered separately, at the hierarchy parent (not inside v62/ or v63/). For prior v0.61 verification use the original separate v0.61 key. Protect keys (POSIX 0600). Do not distribute keys with the public report or code.

Python 3.12.16, cryptography, NumPy and system patch are used by the inherited bootstrap. Frozen code/model and data hashes are in freeze_v63.json. SHA256SUMS_v63.txt checks archive member content; it is not a public-key signature. The exact parent archive hashes are included.

## Verify records and native evidence

From hierarchy parent:
```sh
python v63/verify_v63.py
python v62/verify_v62.py
```
The v0.63 verifier authenticates all archived runs, score labels, source and question identity, exact parent output match for reused cases, code snapshots, actual native revision traces and auxiliary bundles. Tamper, context and purpose checks must reject.

## Run the bounded Level 0 responder
```sh
python v63/cli_v63.py --demo
printf '%s\n' '{"sentences":["Cedar Hall opened in 1902.","The opening year of Maple Hall was corrected from 1902 to 1904."],"question":"When did Cedar Hall open?"}' | python v63/cli_v63.py
```
The controller state is in-process. A previously emitted answer whose proof changes is first revoked; repeating the revised evidence can yield the new answer at the next turn. No external action is performed. The demo recording already exists; use a separate working copy if regenerating with --record.

## Reproduce evaluation in a separate workspace copy
```sh
python v63/evaluate_v63.py --mode regression --run reproduce_regression_01
python v63/evaluate_v63.py --mode development --run reproduce_development_01
python v63/evaluate_v63.py --mode audit --run reproduce_audit_01 --compare
python v63/evaluate_v63.py --mode legacy --run reproduce_legacy_01
python v63/evaluate_v63.py --mode prospective --run reproduce_exposed_01
python v63/evaluate_v63.py --mode controls --run reproduce_controls_01 --compare
python v63/stress_v63.py reproduce_stress_01
python v63/evaluate_v63.py --mode fresh --run reproduce_fresh_01
```
Unique run names are required. The evaluator writes raw decisions and per-row native authenticated receipts. Do not overwrite archived runs. A replay of the scored prospective corpus is no longer a fresh test. A replay is not a new independent corpus.

The three implementation snapshots (initial pilot, refined and final) correspond to authenticated recorded run code hashes. All primary scores use final frozen code. v0.63 is a bounded decision-integrity improvement, not general natural-language comprehension; persistent independent per-claim root revocation across sessions is unimplemented. No upstream repository was changed.
