# RHEA Preliminary Test Report

**Scope:** Three currently uploaded RHEA PDFs, two additional RHEA papers already available in the working environment, and four available RHEA-Crypt v5.6 Python source snapshots. This is a preliminary reproducible audit, not a certification of the full RHEA/Sentinel system.

## Executive summary

- The previously alleged counterexample to the parent-reseal stability claim was an arithmetic error. The claim holds for the stated reseal map and stability function throughout the memory-gate region.
- Several equation-level properties can be established conditionally, but the canonical papers do not always state the conditions needed for global boundedness, trust invariance, memory-mediated hysteresis, or bifurcation claims.
- The guard-trust snapshot passed syntax checks, 10,000 mixed-event fuzz steps, deterministic replay checks, and 1,000 randomized reseal-anchor contraction checks.
- BRM create/update/decrypt and internal AES-GCM round trips passed using a test-only compatibility shim backed by `cryptography` because PyCryptodome is unavailable in this environment. Ciphertext tampering and AAD-context mismatch were rejected.
- Three reproducible metadata/validation defects were found in the available historical source snapshot: forged BRM hashes are accepted on import; resealing leaves `symbolic_hash` stale after state changes; and the internal-key fingerprint validator accepts non-hexadecimal 64-character strings.
- The consolidated guard could not be integration-tested because several required local modules are absent. These source files may be historical snapshots and should not be presumed to match the user's current version.

## Test results

### A. Replication reseal stability function

The paper defines

`V(H,T) = H^2 + 2 max(1-T, 0)`

with reseal

`H' = 0.8 H + 0.08`, `T' = 0.8 T + 0.2`.

For `H > 0.45`, the entropy contribution is

`(H')^2 - H^2 = -0.36 H^2 + 0.128 H + 0.0064 < 0`,

because its positive root is `H = 0.4`. For `0.7 < T <= 1`, the trust contribution is `-0.4(1-T) <= 0`; for `T > 1`, both positive-part terms vanish and the trust contribution is zero. Therefore `V(H',T') < V(H,T)` throughout the stated gate `H > 0.45, T > 0.70`.

A deterministic one-million-sample randomized check found zero violations. This proves the narrow algebraic claim for the specified map/function; it does not prove full-system Lyapunov invariance, child stability, or safe propagation.

### B. Canonical recovery equation

Given `dPhi/dt = epsilon(Psi-Phi) - d Delta` and `Delta = Psi-Phi`, substitution gives

`dPhi/dt = (epsilon-d)(Psi-Phi)`.

Thus convergence with fixed `Psi` depends on `epsilon > d`; equality freezes `Phi`, and `epsilon < d` reverses the sign of the correction. The paper should state the intended coefficient restrictions.

### C. Entropy boundedness

For a scalar equation `dS/dt = q(t) - lambda S`, if `lambda > 0` and `|q(t)| <= Q`, then

`|S(t)| <= |S(0)| exp(-lambda t) + (Q/lambda)(1-exp(-lambda t))`.

This gives a valid conditional boundedness result. In the canonical formulation, the entropy-derivative contribution must also be bounded; bounding the `tanh` forcing alone is insufficient. In the cellular model, bounded Laplacian forcing and positive damping yield the analogous result.

### D. Trust range

The trust equation's relaxation term does not alone guarantee `T` remains in `[0,1]`. A valid parameter example gives an equilibrium outside that interval. An invariant-range proof, parameter restrictions, saturation, or another range-preserving mechanism is required if bounded trust is a contract of the model.

### E. Memory closure

The displayed continuous memory equation tracks a trust-weighted blend of `Psi` and `Phi`, but `M` does not feed back into the other displayed continuous equations. Memory tracking is established by the formula; memory-mediated hysteresis in the full system requires additional coupling or event-driven control that uses `M`.

### F. Type-II bifurcation condition

The Type-II paper gives `dS/dt = alpha Delta - lambda T` and `dT/dt = -beta(dS/dt) + gamma B`, then states the critical condition `beta alpha - lambda = 0` from `partial(dT/dt)/partial S = 0`.

If `Delta`, `T`, and `B` are independent of `S` in the displayed equations, then `partial(dT/dt)/partial S = 0` identically, while substitution gives `dT/dt = -beta alpha Delta + beta lambda T + gamma B`. The stated critical condition does not follow from these equations alone. A missing dependency or additional dynamical equation may resolve this, but it needs to be specified.

### G. Hybrid reset map

The hybrid-basin paper states `|g_E| < 1` and `|g_T| < 1` for reset gains and includes optional cross-coupling terms. If cross-coupling terms are zero, those inequalities give componentwise contraction in the diagonal reset map. If cross-coupling is nonzero, the diagonal-gain inequalities alone are insufficient: for example, gains `0.5, 0.5` and cross-couplings `1, 1` yield reset matrix eigenvalues `1.5` and `-0.5`, so the map is not contractive. The paper notes cross-coupling is usually zero; the assumptions should explicitly preserve that restriction or bound the full reset matrix norm/spectral radius.

### H. Available source snapshot tests

| Test | Result |
|---|---|
| Python syntax compilation, four source files | PASS |
| BRM create/decrypt | PASS |
| BRM update/decrypt | PASS |
| Internal AES-GCM round trip (compatibility shim) | PASS |
| Ciphertext tamper rejected | PASS |
| Wrong AAD/context rejected | PASS |
| BRM import of altered `payload_hash` and `symbolic_hash` | FAIL: altered hashes accepted |
| BRM reseal updates `symbolic_hash` consistently | FAIL: state changes, stored hash remains stale |
| 64-character non-hex profile fingerprint rejected | FAIL: malformed value accepted |
| Guard-trust mixed-event fuzz, 10,000 events | PASS: finite and bounded tested fields |
| Guard-trust deterministic replay | PASS for tested numerical fields |
| Guard reseal anchor-distance test, 1,000 randomized states | PASS: no increases in tested Euclidean deviation |
| Full consolidated guard integration | BLOCKED: required local modules absent |

**Crypto test caveat:** the environment lacks PyCryptodome. The BRM/internal-crypto tests used a minimal AES-GCM API compatibility shim backed by the installed `cryptography` package. This tests the application-level envelope and AAD logic, but is not a test of PyCryptodome integration itself.

## Not independently reproduced

- The reported CUDA cellular-automaton outcomes and reduced-order-model regression accuracy: underlying source, coefficients, configuration, and logs were not included in the paper PDF.
- The hybrid-basin atlas and reported radius/basin metrics: the paper describes an empirically recovered drift estimator and harness but the complete estimator and test artifacts were not available in the current source set.
- The Gödel-paper arguments: the full source text was not included in the currently uploaded PDFs, so no full proof audit is claimed here.
- The reported 454-event guard test and executable tamper tests: no raw event log or full deployed executable was available for independent reproduction in this run.

## Scripts and environment

Probe scripts in this report directory:
- `math_probe.py` — reseal grid, bounded-input sanity check, reset-map counterexample, and Type-II derivative check.
- `runtime_probe.py` — BRM and internal-crypto runtime probes with the test-only AES-GCM shim.
- `metadata_probe.py` — BRM metadata import and key-input validation probes.
- `guard_probe.py` — reseal contraction, mixed-event fuzzing, and deterministic replay checks.

The scripts are test harnesses for the available snapshot, not part of the RHEA product code.
