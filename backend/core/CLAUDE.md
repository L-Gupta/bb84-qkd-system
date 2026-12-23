# backend/core/

## Purpose
The simulator. It has no web code.

## Contents
- `__init__.py`: public names, and `QISKIT_AVAILABLE`.
- `bb84.py`: `BB84Protocol.execute` runs the protocol: send, lose or disturb, compare bases, then
  post-process. Returns a `BB84Result`.
- `finite_key.py`: `postprocess` and its steps: error bound for the sample size, error correction,
  verification and key shortening.
- `key_budget.py`: `forecast_budget`, estimates how many transmissions a key needs. Only tests use
  it so far.
- `eavesdropper.py`: `Eavesdropper`, measures and resends a share of the qubits, and
  `calculate_expected_qber`.
- `qubit.py`: `Qubit`, an ideal qubit in the Z or X basis.
- `qiskit_bb84.py`: `QiskitBB84Protocol`, the same protocol with probabilities from Qiskit
  circuits.
- `qiskit_qubit.py`: `QiskitQubit`, a single qubit as a Qiskit circuit. The protocol doesn't use
  it.

## How it fits in
Used by `backend/api/routes.py` and `experiments/`. The theory is in `docs/PROTOCOL.md`.

## Gotchas
- X rounds measure errors and Z rounds become the key. The two are never mixed.
- `accepted` decides everything. When it is false, both final keys are empty.
- `PHASE_ERROR_LIMIT` (11%) applies to the upper bound, not to the measured rate, so a clean run
  can still be rejected.
