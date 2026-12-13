# RHEA-QCI v0.58/v0.59 delta

This folder provides the **native meaning-construction research delta** and authenticated evaluation data. It is intentionally **not an all-in-one RHEA installation** and does not contain the parent v0.56 157 MB archive or cryptographic receipt keys.

**Unpack next to the recovered parent `v55/`, `v56/`, `v57/` directories.** See `v59/REPORT_v59.md` for hierarchy, limitations, SHA-256, tests and replay instructions.

Required parent: original RHEA Native Atomic Event Formation v0.56 ZIP, SHA256 `c7ad9415b64d2c7d730d4b7dc95750f91a9dd8891c6888a6883eca429611e227`; unchanged native audit/bootstrap.

New source:

- `v58/native_meaning_graph_v58.py` / `v58/probe_v58.py`: typed graph and selected-v56 adapter.
- `v59/compositional_span_v59.py` / `v59/probe_v59.py`: bounded temporal role-span constructor and unchanged PMR gate integration.
- `v58/evaluate_v58.py`, `v59/evaluate_v59.py`: reproducible complete comparisons and encrypted receipts.
- `v59/verify_v59.py`: checks every recorded receipt, code SHA, cross-batch coverage and tamper/wrong-context rejection.

**Security:** Keep `RHEA_v58_Receipt_Key.bin` and `RHEA_v59_Receipt_Key.bin` in the directory *above* `v58` and `v59`, and never publish them. They are deliberately excluded from the ZIP. The archived parent v0.56 key is also separate.

**Scientific limitation:** The new *unseen human-authored positive* test remained 0/14; the architecture is still an experimental temporal semantic constructor, not general natural-language understanding.
