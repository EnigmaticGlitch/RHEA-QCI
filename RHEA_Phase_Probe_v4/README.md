# RHEA Quantum Conventional Interface, round 4

With NumPy installed, extract the archive and run python run.py in normal mode (assertions enabled). Torch CUDA and Torch CPU are selectable through automatic detection; this run used NumPy on an AVX2-capable CPU. The Torch paths were not executed.

The sparse register begins in the zero basis state. Each stored term has a signed 64-bit index and a complex128 coefficient. H combines contributions before dropping exact zeros. T updates a phase, and CX permutes indices. The shared positive radius, threshold, reseal and drive use the round 3 scalar representation. Gates stream into the register. Each gate in the main tests is followed by a threshold-triggered contraction, an idle check and a radial drive. Direct measurement sums weights of matching indices. The 63-qubit limit comes from index width.

The dense comparison samples a single output marginal per checkpoint and compares every amplitude; it uses the round 3 implementation through 12 qubits. The larger cat-state circuits use the analytic probability sin²(kπ/8) as the independent reference. A no-reseal control checks the same phase experiment at each width. Stored array payload excludes Python objects, radius metadata and temporary arrays used to merge Hadamard outputs. Timings are single-host observations. Results are seeded; timing varies between runs.
