# RHEA-QCI Native Recursive Proposition and Referent Identity — v0.60

This ZIP is a **research delta**. It is not a stand-alone application, trained neural model, demonstrated quantum computer, or independent evidence of broad natural-language understanding.

**Required parents:** v0.56 selected baseline, then experiment deltas v0.57-v0.59. Extract to a working directory so `v60/` is a sibling of `v56/`, `v57/`, `v58/`, `v59/`. The unchanged parent archive is not bundled.

**Key separation:** Authentication receipts are included; the secret 32-byte key is not. Recover `RHEA_v60_Receipt_Key.bin` via private distribution and place it in the parent session directory, with restrictive permissions. Never publish the key with the receipts.

**Frozen sources:** `v60/referent_proposition_v60.py` SHA-256 `b332f7fc3e1cbee423bacf29cd22bafa160814c022569d9b30a9d95a77c79153`; `v60/probe_v60.py` SHA-256 `5ee26f2edf473fba14823210c4f13aa95ee39924f04fea8c97041de6a927a6b6`.

**Data split:** 4,518 inherited cases, 166 synthetic controlled cases, 25 previously exposed cases, and a 37-case reserved within-corpus SQuAD fixture. Source hash freezes before the heldout test; no subsequent tuning on reserved questions. The independent human-positive rate did not improve (1/25).

**Exact reproducibility:** `python v60/verify_v60.py` authenticates 4,746 preexisting decision records and validates source SHA-256. To compute fresh outputs, use `v60/evaluate_v60.py` with the original inherited hierarchy, but do not misrepresent a replay of the now-exposed holdout as independent evaluation. Detailed methods and limits are in `v60/REPORT_v60.md`.

**File policy:** `v60/runs_v60/` includes only seven final SHA-verified batches, not discarded early variants. `v60/method_comparison_v60.json` contains development ablations. All contents remain compatible with source-hash checks; no scripts were rewritten for packaging.

**Licensing:** SQuAD-origin excerpts/questions are CC BY-SA 4.0; attribution details in `v60/REPORT_v60.md`. Other source and documentation retain their existing status; inclusion here does not imply permission to redistribute parent files under a new license.
