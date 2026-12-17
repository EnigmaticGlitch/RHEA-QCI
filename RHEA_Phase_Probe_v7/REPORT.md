# RHEA Quantum Conventional Interface — round 7

## Question and controls

Can layout changes remove the round 6 Bell-pair bottleneck, what does that cost, and is there a state where every possible ordering requires a larger bond? All online tests see one incoming gate at a time. The offline graph certificate receives the final graph and never feeds the controller. Computation is a classical complex128 simulation with a shared isotropic RHEA reseal, idle check, and radial drive after each accepted logical gate. Layout maintenance itself issues no additional RHEA event.

## Implemented mechanisms

Two inverse arrays map wire labels to tensor sites. A logical SWAP exchanges two labels in constant time without altering tensors. Before a distant CX, two visibly independent one-site tensors (unit left and right bonds) can be made adjacent by moving a tensor reference and repairing the map. This implementation uses Python list insertion and deletion, each O(n) worst case. The positions-crossed counter measures logical displacement, not every pointer copy in Python. Otherwise, physical neighboring tensor SWAPs and matching label exchanges route the gate, one SVD per routing step. A rejected local split preserves that step's logical state. Previously completed routing steps may have changed its layout. Singular values below eps times matrix dimension times the leading value are discarded as in round 6. Peak entries count persistent tensor coefficients, excluding workspace and maps.

## Results and independent evidence

* The fixed-order replay of seven Bell pairs requested rank 128 at cap 64. The identical preparation/permutation prefix completed at cap 128. The online implementation also decoded and checked the two analytic phase-sensitive amplitudes after a logical phase gate.
* At 128 pairs, both the permutation and direct nonlocal-CX families peaked at bond 2 and 1024 complex coefficients. Both used 256 SVDs for preparation and decoding. The permutation family processed 8128 logical SWAPs. The direct family made 127 singleton moves with total displacement 8128. Both families have quadratic position displacement or logical SWAP count in this benchmark; compact tensors do not imply constant routing cost.
* Four seeded random circuits of 48 gates at each of 4, 6 and 8 qubits were checked against a separate NumPy bit-indexed dense evaluator. Every amplitude after every gate was checked, including nonlocal CX, logical SWAP and both control orientations. The 576 checkpoints reached maximum absolute error 9.17e-16 or less.
* The 14-wire graph from seed 701 has 42 edges. Its graph-state amplitudes are independently given by (-1)^(sum of edge bit products)/128. All 16384 final amplitudes were checked. At cap 128 the controller reached bond 128 and used 152 tensor routing swaps. A cap-8 run rejected an intermediate update; its local numerical rank is not the final-state lower bound.

## Certificate of the optimal final-state MPS bond

Across a subset S and its complement the graph-state amplitude matrix has signs (-1)^(x^T A y), up to row/column phase factors, where A is the cross-cut adjacency over GF(2). Row labels x produce 2^rank(A) distinct binary characters of y. The distinct rows are orthogonal, giving complex Schmidt rank 2^rank(A). An MPS bond must support this rank. Successive Schmidt decompositions achieve the cut ranks for a fixed order.

The code computes each subset cut rank by binary Gaussian elimination. The histogram includes all 3432 oriented seven-wire subsets (1716 unordered balanced cuts). Every balanced cut requires bond at least 16. To determine the best peak over a complete ordering, the subset dynamic program stores the minimum possible maximum cut rank over orderings ending with that prefix. Its recurrence is best(S) = max(rank(S), min over q in S of best(S without q)), starting from zero for the empty set. This covers all prefixes with 2^14 subset states. Reconstructing one optimizing order yields peak bond 16; independent complex SVDs on the explicit state confirm all 13 ranks. The exact certificate concerns representation of the final state. Its exponential offline search is excluded from online layout performance and provides no efficient general-purpose ordering algorithm.

## Reproduction

Extract and run OPENBLAS_NUM_THREADS=1 python run.py on Linux or macOS with NumPy installed and assertions enabled. On Windows PowerShell set $env:OPENBLAS_NUM_THREADS="1" then run python run.py. Recorded backend: NumPy CPU, AVX2 available. Torch/CUDA paths were not exercised. JSON includes complete graph edges, the ordering witness, cut counts, realized costs and wall times. Timing entries cover different gate counts where the online run includes decoding, and should not be used as a direct speedup comparison. Differences in SVD implementations can affect numerical ranks of near-zero modes.
