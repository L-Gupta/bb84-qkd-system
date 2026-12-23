# backend/tests/

## Purpose
Pytest suite for the simulator and API.

## Contents
- `__init__.py`: package marker.
- `test_bb84.py`: rules both simulators must follow, such as no key on rejection and equal results
  for equal seeds.
- `test_finite_key.py`: error bound, hashing, error correction and the budget planner, against
  reference values.
- `test_eavesdropper.py`: interception, statistics and expected error rates.
- `test_qubit.py`: ideal qubit behaviour.
- `test_qiskit_bb84.py`: the Qiskit protocol.
- `test_qiskit_qubit.py`: the Qiskit qubit.
- `test_api.py`: response shapes, invalid input, and rejected runs in a batch.

## How it fits in
Run with `PYTHONPATH=backend` from the repo root.

## Gotchas
- The two Qiskit files fail to load when Qiskit isn't installed.
