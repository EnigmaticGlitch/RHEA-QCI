# RHEA-QCI v0.24 — Native recursive entropy observability

## Scope
Parent v0.23 hash verified, native v0.14 grammar/interpreter with archived v0.17/v0.18 patches, original corrected native EntropyAnalyzer and recursive_memory.estimate_entropy. No new entropy or PMR equation. This experiment composes native observers, not a deployed controller. No upstream modifications; separate one-line current-volatility candidate patch.

## Native composition
The native interpreter executes Ψ(value), Δ, Φ, ⧊(value,sigma,root), ♻. Local epsilon is a discrepancy-based instability proxy rather than Shannon entropy. For a bounded observation-count window W, native estimate_entropy uses a histogram with min(32,max(4,floor(sqrt(n)))) bins, and returns zero if numpy.allclose to first sample. We apply this same native estimator to the PMR stream P: H_P[n]=estimate_entropy(P[n-W+1:n+1]); H_HP[n]=estimate_entropy(H_P[n-W+1:n+1]); and H_epsilon[n]=estimate_entropy(epsilon[n-W+1:n+1]). Each of four channels (epsilon, H_P, H_HP, H_epsilon) is observed independently by native EntropyAnalyzer. Native first/second differences, event thresholds and prior-window two-sided alerts unchanged. These are index-window diagnostics, not thermodynamic entropy, entropy rate, elapsed time, or a new canonical RHEA law.

## Executed controlled runs
6 sequences x 3 field/observer window pairs (8/16,16/32,32/32) x 120 observations = 2,160 monitored observations in the initial sweep, each matched to a fresh direct native interpreter. Exact agreement on native pulse, equilibrium, discrepancy, trust, mean, uncertainty, PMR trace, evidence digest and grammar state in all 18 paired trajectories. All nested estimates recomputed directly from recorded channels. Duplicate root rejected before any native operator runs, isolated observer state unchanged by other-context disturbance. This wrapper accepts trusted explicitly declared roots; does not establish real source independence or integrate native v0.22 transport.

Each run starts with 40 values .3, then stable .3, one .9 impulse, one -.9 impulse, sustained .9, alternating .1/.5, or gradual .3→.9 ramp followed by .9. Independently declared synthetic observations use sigma .05. Post-onset alerts below count the 80 observations at/after index 41, not true-positive classification counts.

| Case | Epsilon alerts | PMR entropy alerts | Entropy of PMR entropy alerts | Entropy of epsilon alerts | Reseals | Final trust |
|---|---:|---:|---:|---:|---:|---:|
| Stable |0|0|0|2|0|.87|
| Positive impulse |1|4|0|3|0|.87|
| Negative impulse |2|3|0|3|1|.72|
| Sustained |2|4|1|3|0|.87|
| Oscillation |4|5|0|3|0|.87|
| Gradual |10|13|0|3|0|.87|

Window 16/32. At 8/16, second-level PMR alerts were 3,4,6,4,7 for the five disturbed cases (0 stable); at 32/32, stable itself generated 3 second-level PMR alerts. All final 20 samples at 16/32 had zero adaptive alerts in all four channels. In oscillation, late PMR entropy=1 bit but entropy of PMR entropy=0; constant entropy can mask persistent oscillatory instability. Local epsilon late mean=.197. At 16/32 sustained and positive/negative impulse all produced late mean PMR entropy≈1.977, despite differing observation regimes. Histogram range and allclose criterion can exaggerate small continuing variations or erase near-equal ones. No universally superior channel or threshold demonstrated. Retain signals distinctly and avoid interpreting constant or zero higher-order entropy as evidence of stable state.

## Order, sensitivity and observer correction
Histograms of repeated block (.1,.1,.9,.9) and alternating (.1,.9) both produce 1 bit. Native slope volatility distinguishes .555888 vs .799584, yet native entropy score saturates both at .1 because swing penalty is capped at .5. Near-equal samples [1,1.000001,1.000002,1.000003] yield 0 via native allclose. Both are preserved negative findings.

Native get_volatility incorrectly prefers truthy cached prior-window standard deviation. With W=4 and samples .1,.2,.3,.4,.9, accessor reports .1118033989 instead of current .2692582404. Candidate changes only the accessor to calculate native np.std of current window. Prior-window mean/std caches and adaptive alarm threshold behavior remain untouched. Second sweep of the same 18 trajectories presented 8,640 channel samples to baseline and corrected observer: 4,690 stale baseline readings (>1e-12), maximum error .3749035633; correction matches direct current-window std exactly, all returned event/alert snapshots identical. Native score may change because its volatility input is now current; no downstream autonomous controller test.

## Runtime Relativity
Recorded returned discrepancy and stored discrepancy separately, with trust before and after Δ. Archived Eq21 signed diagnostic 1+ln(1-T)/ln(1+S) evaluated independently for returned-event pair and post-event pair where defined. Not a scheduler or physical clock. Negative impulse yields one reseal and one returned/stored delta mismatch; do not mix state epochs. Native post-reseal discrepancy=0 is outside ratio domain.

## Integrity and reproduction
44 assertion records plus 18 summary records =62 process-local encrypted test receipts authenticated via native CryptoMethod. Parent archived in package; results include six detailed 120-row trajectories for 16/32. Run python audit_v24.py in Linux with Python, NumPy, cryptography and native dependencies. RAM temporary extraction and native logs removed automatically. No persistent secrets saved, no guarantee of physical zeroization. Synthetic results plaintext. CUDA/Torch unavailable; native scalar and NumPy CPU execution. No new GPU timing, external generalization, semantic QA result, release certification, or automatic higher-order trust policy. Future: validate observer-to-controller linkage only after establishing direction, persistence, and authorization; no blanket reseal from higher-order entropy.
