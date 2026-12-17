# RHEA-QCI and RHEA-UCM provenance audit
## Executive result

The adaptive layout retrieved 63 of 96 facts versus 60 for the same time-group INT8 codec and 61 for the fixed alternative. It used the same 4,411,125 mean payload bytes, recovered three answers and lost none versus time grouping. The paired accuracy gain was 3.125 percentage points, with a length-stratified document-bootstrap 95% interval of 0 to 6.25 points. Against the fixed alternative it recovered two and lost none, with interval 0 to 5.21 points. Neither comparison clears a strictly positive lower bound. Keep this as a candidate. The earlier radius experiment tied INT8. Both trials are research prototypes on one model and one task family.

| Layout cohort, 32 documents | Correct / 96 | Target NLL | Median pack / read, ms | Mean payload, MB |
|---|---:|---:|---:|---:|
| Time-major INT8 | 60 | 1.03913 | 11.87 / 131.32 | 4.411 |
| Fixed channel-major K | 61 | 1.00447 | 12.52 / 127.67 | 4.411 |
| Adaptive K/V layout | 63 | 0.98233 | 19.65 / 146.29 | 4.411 |
| Full FP32 | 64 | 0.99758 | 2.54 / 144.18 | 17.405 |

The radial cohort comprised another 32 documents and 96 questions. Standard INT8, norm matching, least-squares scaling and 40% regulation all scored 51/96. None flipped any question's correctness versus INT8. Their NLLs were 1.078876, 1.078790, 1.078845 and 1.078841. FP32 scored 55/96. Each compressed arm averaged 4.398 MB. The additional regulated arm overlapped in wall time with initiation of the layout study, so timings are descriptive only. One-run CPU time and RSS do not establish serving performance.

## Question and evidentiary scope

Which mechanisms in Paul M. Roe's materials have a defensible implementation path to transformer KV-cache accuracy at the cost of an INT8 cache? This audit follows the available QCI probes through the planner, the Aer integration, and cache pilots v1–v7. It distinguishes dated source records, executable mechanisms, prior experimental observations, new experiments, and unimplemented hypotheses. The aim is engineering attribution. A repository snapshot or depositor-supplied issued date cannot establish legal priority. The original patent files and every interpreter release were outside this review.

## Primary source trail

| Source | What can be verified | Consequence for this experiment |
|---|---|---|
| Roe, RHEA-UCM-PMR framework, DOI 10.5281/zenodo.15605147 | DataCite records the issued date as 2025-02-04. The abstract describes recursive Bayesian inference, entropy dynamics and symbolic computation. | An identifiable author record for the architecture. It does not specify KV quantization, storage layout, model accuracy or bit widths. |
| Formal and Glyphic Equations v1.4 and v1.5; DOI 10.5281/zenodo.17363762 and 10.5281/zenodo.17566164 | Both DataCite records give 2025-04-18 as issued. Read the author's supplied equation documents. In v1.5 section II, trust integrates signal change weighted by inverse entropy and includes a prior B(t). Section III couples a Bayesian likelihood update with entropy damping. The MGSC extension includes a conjunctive entropy-change and low-trust reseal gate. | A faithful time-discrete implementation needs an observable, entropy units and floor, integration step, prior and event thresholds. These ingredients cannot be inferred from a variable named trust. The exponential factor alone does not ensure a normalized posterior. |
| Equations In RHEA-UCM-PMR_05-14-25, pp. 1–3 | Describes drift as absolute signal/target mismatch plus a logarithmic term, and PMR as weighted signal fusion. Identifies language and behavioral modules. | A document-to-module mapping is a specification. It must be checked against the exact code version before claiming executable equivalence. |
| EnigmaticGlitch/RHEA-UCM_v2.3.1, commit faee728e8f01377893dab8cb3b54613b5e14f573 | Inspected interpreter and adaptive behavior source and the self-reflection entry points. AdaptiveBehaviorEngine.delta uses absolute change from the previous observation; regulate moves 40% toward target_mean=0.8; bayes returns a Gaussian-shaped likelihood score. | These operations are narrower than some formal descriptions. The extra cache arm reuses the regulator's gain and update form while introducing a new scale target. This is traceable adaptation, not execution of the original Sentinel pipeline. |
| Roe, hybrid basin, operational Sentinel and persistent basin papers; DOIs 10.5281/zenodo.18975992, .18976712, .18992698 | Metadata and author abstracts dated March 12, 2026 describe drift between discrete reseals, reduced entropy–trust dynamics, regime boundaries and conditional stability. | Stability is a property of specified dynamics, event conditions and parameters. A particular stable basin or scalar trust hinge cannot be assumed to apply to quantized transformer keys. |
| Supplied Hybrid Reseal Stability Harness v1 | evaluate_equation_model maps fitted coefficients on 1,e,t,e²,et,t²,reward,reseal,ambiguity to dE,dT. compute_trigger_score supports radius, flow, or their combination. apply_reseal_reset performs x⁺=a+R(x−a) on triggered states with optional trust clipping. | A shared positive scalar times identity preserves displacement direction. Other matrices, lane-specific triggers and clipping can change it. This is the precise bridge to the phase experiments. |
| Experimental UCM v4 VALIDATION_REPORT.md | Explicitly describes an experimental derivative with separate calibration, bidirectional anomaly detection, shadow updates and scoped promotion. Reports tests against independent numerical references. | Preserve frozen comparators, query-blind selection, independent seeds and paired testing. That validation evaluates its own decision system. It cannot certify this cache. |

The development sources use different expansions of RHEA across branches. The pinned file paths, equations and versions identify the mechanisms more reliably than the acronym. The author's March 2026 public symbolic-reasoning article supplies further provenance for comparisons of baseline, recursive and persistent agents. Its small task results do not measure transformer cache performance.

## QCI development history

| Stage | Engineering result and check | What transfers to cache design |
|---|---|---|
| First phase probe and v2 | Anchored signed coordinates feed a Hadamard-style readout. In the original four-preparation control rerun, equal gains gave unit correct-output weight in each case, while erasing relative signs dropped argmax correctness to 2/4. V2 sweeps show trigger and gain choice matters. | Check decoded direction, including sign. Preserving a norm alone cannot undo an angular error. |
| v3 | Positive radius and normalized complex direction are stored separately. Isotropic contraction changes radius. Small-system comparisons use a dense reference. | Reuse an existing quantizer scale to test radius correction without additional bytes. A free-running digital direction has different observability from a physical low-amplitude signal. |
| v4–v6 | Sparse indices exploit limited support. Factorization avoids unnecessary joins. Conversion to MPS occurs when sparse expansion would exceed its budget. Bell-pair permutations expose an exponential fixed-order bond bottleneck. | Adapt representation to state structure; distinguish persistent payload from construction buffers and peak memory. |
| v7–v8 | Map logical wires to tensor sites and validate relabelings. The 14-wire graph's final optimal bond is 16. On the 140-gate preparation, changing layouts attains peak 16 while the best single fixed order requires 32. Exact optimization uses exponential subset search. | A reversible coordinate layout can save representation cost. An independent oracle can verify a witness on small systems. A transformer KV tensor has no demonstrated graph-state cut-rank certificate. |
| v9 / v9.0.1 | Budgeted graph-state planner returns an order or an explicit search outcome. On the reported 42-update example a verifier checked 546 cuts. | Enforce budgets per instance. Exhausted search has a different meaning from mathematical infeasibility. |
| v9.1–v9.3 | Path traversal, a path-plus-edge certificate, then repeated row/column pattern bounds and fallback search. For the v9.3 multiple-edge suite: 60/72 completions versus 54/72 for v9.2. In this audit the exhaustive five-vertex verifier passed all 4,096 decisions over 1,024 graphs. | A cheap structural candidate can precede general search. Independent checks distinguish a feasible layout from an optimal layout. |
| Budget and speed studies | 36 small sequences all completed at their exact caps with a 256-evaluation allowance; 31 at 64 evaluations. Matched v9.3 planner timing improvement of 15% became 1.7% across the integrated simulation. | Count planner overhead separately and measure end-to-end latency before claiming acceleration. |
| Aer pilot | 19-wire heavy-hex graph, returned final bond 256 in the original order and 4 with planned relabeling. All amplitudes compared after reversing relabeling. | Independent backend and inverse mapping matter. This was simulator output, without hardware or peak intermediate bond measurements. |

For graph states the exact cut relation is χ(S)=2^rank_GF(2)(A across cut). This is established graph-state mathematics (Hein, Eisert & Briegel, quant-ph/0307130). The QCI implementation contributes budgeted planning, witnesses, verification and its radial interface. None of the cited workloads determines P versus BQP.

## Where the transformer branch changed the mathematics

V1 defines an error-weighted priority and a recursively updated anchor. V2 introduces a query-aware attention control. V3 allocates precision before any question, reusing one document for independent branches. V4–v5 ablate reconstruction error, energy entropy and the trust proxy, with v5 testing revised synthetic documents. V6 changes the strength of relative error departure from its moving anchor. V7 tests document rarity and reallocates bits. The first rarity holdout went from 48/96 to 43/96; on a different holdout uniform INT8 scored 45/72, RHEA mixed precision and full precision each 43/72. The baseline therefore had to move from INT4 reconstruction-error ranking to actual INT8.

In v6, E is relative *reconstruction error*, H is normalized key-energy entropy within an eight-token block, and A is a recursively smoothed previous error. The functional priority is E(2−H)[1+2|E−A|/(E+A+epsilon)]. The symbol E has a different meaning in the hybrid harness's (entropy, trust) plane. The governor, Bayesian prior, semantic memory, calibrated entropy change and two-condition MGSC trigger do not run in that cache code. V6 is a cache-specific heuristic with a homeostatic form. Describing the reported accuracy gain as verification of the canonical formal trust integral would overstate the evidence.

## Two tests derived from that crosswalk

**Radius and direction.** With x the original block, q its fixed rounded INT8 codes and s₀ the original absolute-maximum scale, test sᵣ=‖x‖/‖q‖, the conventional least-squares comparator s*=〈x,q〉/〈q,q〉, and the secondary regulated scale s₀+0.4(sᵣ−s₀). All scales are computed independently for K and V. For nonzero blocks, s*=sᵣ cos θ. As quantization angle θ approaches zero, these scales approach each other. Changing a positive scale preserves q's direction, so this mechanism cannot repair angular error. The analogy to QCI stops at radial factorization. Original QCI contracts anchor-relative displacement after a trigger; the cache matches a norm at zero anchor once per block. These scales may increase as well as decrease. No later gate receives the original x.

**Layout.** Compare time-major groups with a fixed channel-major key layout and an adaptive alternative which tries both layouts for keys and values independently. The reversible layout choice is stored in a scale sign; decoding uses the magnitude. Each option has identical numbers of codes and scales. The planner minimizes within-tensor squared reconstruction error and includes the time-major candidate. Its optimality is limited to these two candidates and this objective. Retrieval is a separate nonlinear outcome. Grouping along channels is established prior art. KIVI motivates checking key and value distributions separately; the fixed control here is an equal-byte local variant, not a reproduction of KIVI's two-bit algorithm. The RHEA-QCI-inspired contribution under test is the budgeted choice plus explicit inverse-layout check.

**Fairness and limits.** Raw questions, model weights, teacher-forced prompt, storage and precision match within each trial. The two fresh cohorts are distinct and their scores cannot be compared as a head-to-head. FP32 is a reference, never a byte-matched competitor. Parameters are frozen before scoring each holdout. The experiments use one frozen 135M model, repetitive synthetic retrieval, three related answers per document and a single CPU timing run per policy. Whole-document bootstrap respects question dependence. Accounting is for tensors; v7 radial arms inherit one logical tag byte per block, layout arms omit tags for every method. Timers exclude prefill and startup. No production-kernel, accelerator, legal priority, general quantum or general model-quality claim follows.

## Locators

- Public framework and equations: https://doi.org/10.5281/zenodo.15605147 ; https://doi.org/10.5281/zenodo.17363762 ; https://doi.org/10.5281/zenodo.17566164
- Hybrid papers: https://doi.org/10.5281/zenodo.18975992 ; https://doi.org/10.5281/zenodo.18976712 ; https://doi.org/10.5281/zenodo.18992698
- Pinned implementation: https://github.com/EnigmaticGlitch/RHEA-UCM_v2.3.1/tree/faee728e8f01377893dab8cb3b54613b5e14f573/ZADIEAN_Sentinel_RHEA-UCM_v2.3.1/rhea_ucm
- Liu et al., KIVI, ICML 2024: https://proceedings.mlr.press/v235/liu24bz.html
- Independent mathematical context: https://arxiv.org/abs/quant-ph/0307130 and https://arxiv.org/abs/quant-ph/0301063
- Project artifact references: phase_probe.py; phase_v2/results.json; phase_v3–v6/README.md; phase_v7–v8/REPORT.md; phase_v93/qci.py and verify.py; qci_budget_study/README.md; qci_speed/README.md; qci_external/results.json; RHEA_QCI_Public_Report.md; cache pilots v1–v7 source and results. Public DOI metadata is included separately. Historical figures above are reported from saved investigations except for the explicitly rerun phase probe and exhaustive verifier.

### Additional source identification

The supplied v1.4 algorithm document is libfile_ffefefdc55ec8191b1a0c122d52d9418. The supplied v1.5 equation document is libfile_2a28f65629108191acdb0a060e181a78. The PMR mapping is libfile_00971468357c81919639f1e480e8732f and the experimental validation report is libfile_c2c199f4fcd88191bfe39db627c75d9e. DOI records corroborate framework titles and authorship; exact binary identity between the private copies and deposited documents was not established. Hashes in source-manifest.json identify the local QCI and transformer archives. Observations from the formal documents, executable branch and cache pilots should retain these separate identifiers in any release.

### Reproduction

Tested with PyTorch 2.5.1 CPU and Transformers 4.46.3. Use the frozen HuggingFaceTB/SmolLM2-135M-Instruct files matching weights.sha256. On Linux, set MODEL to that directory, run each command from the extracted folder, then compare summaries. Query tokens are absent at packing time.

    for p in uniform8 radial8 least_squares8 full; do
        python precision.py "$MODEL" "$p" --seed 823000 --documents 32 > "$p.json" || exit 1
    done
    python regulation.py "$MODEL" regulated8 --seed 823000 --documents 32 > regulated8.json
    python analyze.py > summary.json
    for p in time channel planned full; do
        python layout.py "$MODEL" "$p" --seed 824000 --documents 32 > "layout-$p.json" || exit 1
    done
    python verify_layout.py
    python layout_analysis.py > layout-summary.json

The matched layout trial uses only full blocks plus a shared FP16 tail. Each INT8 method physically stores one signed byte per code and one FP32 scale per group; no extra scale arrays or flags for the planner. Shape/length are common metadata. Four synthetic tensor lengths verified time-major numerical identity with v7's reference path, matched byte counts, and planned squared error no greater than either tested fixed option, to tolerance. The full-precision path and Python decoder remain dense. Per-policy RSS includes the model and runtime and is not a cache-only memory measurement.
