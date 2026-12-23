# backend/

## Purpose
FastAPI service around the BB84 simulator.

## Contents
- `main.py`: creates the app and CORS, mounts the API. `/` redirects to the docs.
- `core/`: the simulator: qubits, eavesdropper, protocol and key checks.
- `api/`: endpoints and their request and response models.
- `utils/`: key formats and statistics.
- `tests/`: pytest suite.
- `requirements.txt`: production dependencies, without Qiskit.
- `.python-version`: Python version for Render.

## How it fits in
The dashboard calls `api/`, which runs `core/` and formats results with `utils/`.

## Gotchas
- This folder must be on the Python path. Imports are `core.*` and `api.*`, not `backend.core.*`.
