# RHEA-QCI v0.66 - Native code optimization and compositional semantic induction

Zadien Labs / RHEA-UCM-PMR research. December 13, 2026.

Status: **bounded experimental candidate**. Not a general-purpose LLM replacement.

## What is new

- `code_optimization_v66.py`: optional bounded per-request caching of four native pure functions, plus a conservative early precheck of impossible binder starts. Does not cache PMR scores, authority decisions, encryption keys or model admissions. Caches clear after each `probe_v66.answer` request.
- `compositional_induction_v66.py`: derives two complete typed nominal-event source/question frames and four explicitly witnessed nominal-to-finite predicate correspondences from 16 supervised positive examples, rejecting 168 frozen negative contrasts. Its construction preserves complete exact evidence spans, provenance, contradictions and strict role identities.
- `probe_v66.py`: always obtains the v0.65.1 answer first. Preserves all emitted parent answers and all parent states except eligible `NO_REPRESENTATION` abstentions. New candidates must pass the unchanged native RHEA PMR planner, the separate original factual gate and exact matching nonempty proof roots.
- `governed_replay_v66.py` and `replay_worker_v66.py`: single-worker cgroup-bounded replay with parent-death containment, authenticated journal, atomic resume manifest and explicit disposal of interrupted/uncommitted segments.
- `verify_release_v66.py`: independent verifier of the frozen code SHA256s, 5,688 original case identities and answer/citation comparisons, sealed learning model, source/case hashes, 5,688 encrypted decision receipts, 14 encrypted resource-journal entries, and ciphertext tamper rejection.
- `fit_model_v66.py`: explicit create-only re-fit entrypoint, never overwriting the original model or private key. The deterministic refit produced byte-identical model JSON in this experiment.

## Prerequisites and directory hierarchy

This ZIP is a **delta**. It is not a complete standalone runtime. Restore the previous v0.56 through v0.65.1 lineage as described by the earlier README files, including original interpreter, PMR gate, original authenticated v0.62 and v0.64 models, original private archive keys and v0.64 frozen fixture corpus. The expected **working** hierarchy is:

```
<RESTORED_ROOT>/
  v56/ ... v65/    # prior recovered versions, read-only
  v65_1/           # SRE-governed parent
  v66/             # the contents of this ZIP's v66 directory
  RHEA_v64_Receipt_Key.bin, RHEA_v62_Receipt_Key.bin, ...
```

Use Python in the previously verified environment with `cryptography`, `psutil`, the native RHEA original dependencies and the earlier interpreter restored. The recorded run used Linux, Python on CPU and a 4 GiB cgroup limit. CUDA and Torch semantic kernels were not used. `prctl` parent-death protection and the cgroup admission policy are Linux-specific; this package does **not** demonstrate equivalent Windows Job Object containment.

Keep two new separately distributed private 32-byte files outside the ZIP: `RHEA_v66_Model_Key.bin` and `RHEA_v66_Receipt_Key.bin`. Older versions' keys are also needed to load their sealed models. This archive intentionally contains **no secret key**.

## Independent verification of the frozen experiment

The archived completed replay and data are included under `v66/replay_segments/`; verify them without overwriting them:

```sh
export RHEA_RESTORED_ROOT=/absolute/path/to/RESTORED_ROOT
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python v66/verify_release_v66.py \
  --model-key-file /secrets/RHEA_v66_Model_Key.bin \
  --audit-key-file /secrets/RHEA_v66_Receipt_Key.bin
python v66/test_v66.py
```

`verify_release_v66.py` verifies exactly 5,688 encrypted row receipts; it will refuse missing, modified, truncated or incorrect-source-hash receipts. 14 entries in the encrypted chain-linked journal record 14 committed worker segments. The model key authenticates `model_v66.sealed.bin` and does not replace the separate receipt key.

## Reproduce the model without touching existing research

Use a **new output folder** and a **new unused private key path**:

```sh
python v66/fit_model_v66.py \
  --out-dir /tmp/rhea-v66-refitted \
  --model-key-file /secrets/new-rhea-v66-refit-key.bin
```

This reruns the original native PMR model admission after SHA-256 validating frozen training and contrast data. It compares the resulting deterministic model identity against the delivered original model ID. It refuses to overwrite any previously existing output or key. The regenerated sealed ciphertext will differ because authenticated encryption uses fresh nonces; the raw model bytes were verified identical in the present experiment.

## Re-run the 5,688-case inherited replay

Do not replay inside the delivered read-only evidence directory. Make a new copy of the `v66` sources and model in a separate restored hierarchy, but **do not copy** `replay_segments/`. Then use that copy's `governed_replay_v66.py` with the original provided private keys:

```sh
python v66/governed_replay_v66.py \
  --model-key-file /secrets/RHEA_v66_Model_Key.bin \
  --audit-key-file /secrets/RHEA_v66_Receipt_Key.bin \
  --total 5688 --chunk-max 256
```

Only one worker may run at a time. The governor checks actual memory admission; the pre-existing RHEA System Runtime Relativity diagnostics are not interpreted as wall-clock memory guarantees. An interrupted worker never counts as a committed segment. Restart the same command to resume. Never manually edit the encrypted journal or committed state. All fresh runs need their own private receipts/key if records are redistributed.

## Benchmarks and decision gates

- `evaluation_constructed_v66.json`: frozen **developer-constructed** 32 answerable and 168 negative cases: 168/200 prior, 200/200 candidate, zero new wrong emitted answers.
- `performance_v66.json`: same-process warm ABBA, 80 inherited cases x 4 passes: baseline mean 36.1599 ms, accelerated mean 23.9786 ms, 33.687% lower mean inference latency, no output differences. Initialization and receipt sealing are excluded; this is not a matched external model comparison.
- `verified_replay_v66.json`: all 5,688 previous decision/citation outputs identical; 4,608 previously correct decisions preserved; 14 committed segments, peak worker RSS 1062.78 MiB; mean observed 18.6027 ms, median 9.7002 ms during the governed replay. Across-run timing is not a randomized acceleration estimate.
- `test_results_v66.json`: 41/41 focused checks, including 240 original-versus-optimized binder differential calls, native PMR vetoes and adversarial abstention.

These replay rows are not necessarily independent unique examples. Synthetic generalization to previously unseen entities and dates **is not** independent inference of unfamiliar predicates or blind human-authored prose. Historical natural-prose performance is not improved by the exact-output inherited replay.

## Security / scope / provenance

Proof roots govern authority but do not themselves prove language truth. Hashes and authenticated symmetric encryption detect unkeyed edits under the tested key, not independent authorship by an external third party. The encrypted journal head needs an independent external anchor to detect a capable key holder's truncation or rewrite. The raw cases, learned mappings and model JSON are retained for reproducibility and are not secret; vet content before public distribution. Per-request caches clear, but Python does not guarantee secure zeroization of transient strings. The new model and receipt keys must be kept out of repositories and public releases.

This package contains **no upstream GitHub changes**, no newly claimed canonical equations and no autonomous external tool execution. Parent snapshots and previously authenticated receipts are preserved separately.
