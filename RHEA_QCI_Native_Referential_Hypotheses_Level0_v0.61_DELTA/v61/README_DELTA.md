# RHEA-QCI v0.61 Delta (Research Only)

This is a **research delta, not a standalone application**. To run it, restore the original v0.56 archived hierarchy and its v0.55 and earlier parents, and extract v0.57–v0.60 sibling deltas. The CLI bootstraps RHEA's parent from that preserved archive rather than reimplementing or bypassing native PMR.

New files:
- `referential_hypotheses_v61.py` — evidence-bound adjacent pronoun hypotheses and source-defined predicate equivalence.
- `probe_v61.py` — composes v0.60 read-only with v0.61 and unchanged PMR gate.
- `level_zero_controller_v61.py` — action selection, anomaly baselining and local output revocation.
- `cli_v61.py` — JSON Lines responder; `--demo` illustrates actions.
- `evaluate_v61.py` — source-hash-controlled experimental replay and sealed receipts.
- `controller_tests_v61.py` — real controller scenarios and integrity checks.
- `verify_v61.py` — independent receipt authentication without inference rescore.
- `development_v61.json` — 138 controlled development cases, **not** an independent holdout.
- `runs_v61/` — raw decisions, per-case RHEACryptoMethod receipts, summaries.
- `REPORT_v61.md`, `PUBLIC_PROGRESS_ADDENDUM_v61.md`, `verification_v61.json` — methods, public communication and audit.

The separate 32-byte private receipt key `RHEA_v61_Receipt_Key.bin` is **not** included in this public ZIP. Keep it in the parent session folder, mode 0600, and do not publish it. Archived plaintext test decisions are for reproducibility, not secret storage. Package hashes do not substitute for key-based authenticity; the receipt verifier checks both.

Reproduction:

    python v61/verify_v61.py
    python v61/cli_v61.py --demo
    python v61/evaluate_v61.py --mode development
    python v61/evaluate_v61.py --mode regression --start 0 --stop 500

This code has **not** passed a new independent human-authored natural-language generalization benchmark. See the technical report before claiming otherwise. No upstream source files were modified.
