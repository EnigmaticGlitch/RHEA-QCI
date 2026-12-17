# RHEA-QCI Layout Planner v9.0.1

Find a qubit ordering that fits a chosen matrix product state (MPS) bond dimension after each graph update. The planner uses standard Python. NumPy is optional for independent verification.

## Run the example

Extract the ZIP and open a terminal in the folder containing `qci.py`. On Windows, use `py` in place of `python` if that is your installed launcher.

```sh
python qci.py example.json
```

The example completes all 42 updates at bond 16 using 1,975 cut evaluations. The output is JSON. To save it, use a fresh output filename.

```sh
python qci.py example.json > my-result.json
```

## Supply your own graph

Save the following as `graph.json`. Each pair applies a controlled-Z gate to a register initially in the all-plus state. Applying the same pair twice removes the edge. Wire numbers begin at zero. The accepted range is 1 to 256 qubits.

```json
{"qubits": 3, "edges": [[0, 1], [1, 2]]}
```

```sh
python qci.py graph.json --bond 2
```

## Read the result

- `feasible` means every processed update has an ordering within the bond cap. A completed run includes one item in `steps` per input edge.
- `infeasible` means the search ruled out every ordering for the first failing update.
- `budget_exhausted` leaves feasibility unknown. Increase `--limit` to allow more cut evaluations per update.

Processing stops at the first unsuccessful update. Its one-based input edge number is the length of `steps`. Automation should inspect the JSON status. All three search outcomes exit with code 0. Invalid input exits with code 2 and a diagnostic on stderr.

## Verify the example

```sh
python -m pip install numpy
python verify.py
```

The verifier checks the recorded JSON, all 546 cuts against dense numerical ranks, and two failure controls. Run without Python optimization flags.

## Scope and cost

The planner returns orders for the RHEA-QCI graph engine. State evolution and radial reseal execution belong to the engine. The search tries the previous ordering first. It abandons a prefix when its binary cross-adjacency rank requires a bond above the cap. Complementary cuts share cached results. The evaluation limit counts unique cuts per edge. Runtime and memory also depend on the search history. Worst-case search is exponential.
