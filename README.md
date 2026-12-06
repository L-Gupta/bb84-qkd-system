# BB84 Quantum Key Distribution System

An educational BB84 simulator with ideal-qubit Python and Qiskit backends, a FastAPI service, and an interactive React dashboard. The simulator models intercept–resend, independent measurement flips, and transmission loss. It reports finite-block acceptance and exposes accepted demonstration keys for inspection.

**Use these outputs only for simulation.** A single process sees both parties' private data, the API displays the result, and there is no implemented authenticated classical channel.

## Run locally

From the repository root, create a Python 3.12 environment and start FastAPI.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
PYTHONPATH=backend python -m uvicorn main:app --reload
```

FastAPI serves interactive documentation at `http://localhost:8000/docs`. In a separate terminal, start the dashboard.

```sh
cd frontend
npm ci
npm run dev
```

The dashboard runs at `http://localhost:5173` and uses the local API by default. To enable the optional Qiskit backend and run the full test suite, install the development dependencies with `python -m pip install -r requirements.txt` and run `PYTHONPATH=backend python -m pytest backend/tests`.

## What a run does

- Uses detected, matched X-basis rounds to estimate phase errors on matched Z-basis candidates. The estimate includes a one-sided finite-sample bound, so a zero-error test can still reject.
- Reconciles the candidate strings using one-way Hamming syndromes over public permutations. It budgets every syndrome bit and verifies agreement before extraction.
- Hashes each party's reconciled input independently with a fresh public Toeplitz seed. Output length is capped by the requested length and the model's extractable-bit budget.
- Returns `success: false` and `key: null` when the run rejects. QBER is unavailable when there are no X-basis observations.

The default run uses 8,192 transmissions for up to 256 requested bits. With fewer transmissions, stronger confidence requirements, higher loss, or a heavily biased basis split, an otherwise noiseless run can reject. The planner in `core.key_budget` estimates a fresh block's transmission budget and basis split under the stated channel model.

- [Protocol, assumptions, and research references](docs/PROTOCOL.md)
- [Reproducible baseline and revised experiments](docs/EXPERIMENTS.md)
- [API reference](docs/API.md)
- [Frontend and deployment](docs/FRONTEND.md) · [Deployment configuration](docs/DEPLOYMENT.md)

## Attribution and license

Original project by **Lucky**, University of Wisconsin–Madison. Distributed under the MIT License.
