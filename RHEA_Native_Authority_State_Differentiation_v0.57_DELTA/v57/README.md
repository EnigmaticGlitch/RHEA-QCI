# RHEA v0.57 experimental delta

This is **not** the full engine and not an approved upstream commit. It is a reproducible, independently packaged state-typing and session-output authority research extension for the exact v0.56 baseline. See `REPORT_v57.md` for scope and limitations.

Dependencies: unchanged `RHEA_Native_Atomic_Event_Formation_v0.56.zip` (SHA-256 c7ad9415b64d2c7d730d4b7dc95750f91a9dd8891c6888a6883eca429611e227), separate original v0.56 key, separate v0.57 key, Python/cryptography and native RHEA reconstruction dependencies. Never place receipt keys in ZIP or source-control.

From experiment root (with sibling `v55`, `v56`, `v57` directories):

```
python -B v56/seal_diagnostics_v56.py
python -B v57/verify_v57.py
python -B v57/screen_v57.py
python -B v57/evaluate_v57.py --bounded
python -B v57/sessions_v57.py
```

`evaluate_v57.py` regenerates experimental result receipts with a fresh key, so do not run it over the original received v0.57 files. For reproduction, copy the v0.57 delta to a disposable directory first. `verify_v57.py` is read-only. `RHEA_v57_Receipt_Key.bin` must be one directory above `v57/`. The versioned v0.55/v0.56 directories and archives must never be overwritten.
