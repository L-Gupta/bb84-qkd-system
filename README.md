# BB84 Quantum Key Distribution Simulator

**An educational, full-stack BB84 simulator that shows what an eavesdropper changes in a shared key, and why short blocks of qubits need finite-size statistics before any key can be trusted.**

In BB84, Alice sends random bits encoded in randomly chosen bases, and Bob
measures in randomly chosen bases. Where their bases match, they should hold
the same bit. An eavesdropper who measures and resends disturbs those bits,
so the error rate on a sample of matched rounds reveals her.

The textbook version of that story stops at "if the error rate is below
roughly 11%, keep the key". Real blocks are finite. A clean 4,096-pulse run
cannot prove it is clean, because the error rate is estimated from a limited
sample. This project implements the finite-block version end to end: sampling
bounds, one-way error correction with every leaked bit counted, hash-based
verification, and privacy amplification, all behind a FastAPI service and an
interactive React dashboard.

> **Use these outputs only for simulation.** A single process sees both
> parties' private data, the API displays the result, and there is no
> implemented authenticated classical channel.

## What it does

| Capability | How it works |
|---|---|
| **Ideal-qubit simulation** | Alice encodes independent uniform bits in Z or X single-qubit states; each party picks a basis independently with the same probability `pZ` |
| **Two backends** | A pure-Python simulator and an optional Qiskit backend, with identical channel and post-processing |
| **Channel model** | Independent measurement flips, independent transmission loss, and an intercept–resend eavesdropper that targets a configurable fraction of pulses |
| **Fail-closed finite-key acceptance** | A run produces a key only if the finite-sample phase-error bound, reconciliation and verification all pass; otherwise `success: false` and `key: null` |
| **Parameter estimation** | Matched X-basis disagreements bound the phase error on matched Z-basis candidates with a one-sided Serfling bound, so a zero-error test can still reject |
| **Reconciliation** | One-way shortened Hamming syndromes over four shuffled partitions; every syndrome bit is subtracted from the key budget |
| **Verification** | A universal₂ Toeplitz tag under a fresh public seed checks that both parties agree before extraction |
| **Privacy amplification** | Toeplitz hashing with a fresh seed, capped by the requested length and the model's extractable-bit budget |
| **Budget planner** | `core.key_budget` estimates the transmissions and basis split a fresh block needs under a stated channel model |
| **Dashboard** | Configure a run, then inspect error rates, the phase-error bound, leakage, verification tag length and the accepted key |

## How a run works

```
 Alice: random bits + bases ──► qubits ──► channel ──► Bob: random bases, measurement
                                  │  loss · flips · intercept–resend
                                  ▼
 sift: keep matched bases
   ├─ matched X rounds ─► disclosed, give QBER and the phase-error bound
   └─ matched Z rounds ─► key candidates
                                  ▼
 reject unless  φU = min(1, qX + μ)  is within the acceptance limit
                                  ▼
 reconcile (Hamming syndromes)  ─►  verify (Toeplitz tag)  ─►  privacy amplification
                                  ▼
 accepted key, or  success: false · key: null
```

The estimate uses `qX = x/k` over `k` matched X rounds with `x` disagreements,
and a sampling term `μ` that depends on both partition sizes and the failure
parameter `εPE`. The extractable length is
`⌊n(1 − h₂(φU))⌋ − leakEC − t − ⌈2·log₂(1/εPA)⌉`, floored at zero. The full
derivation, assumptions and references are in
[docs/PROTOCOL.md](docs/PROTOCOL.md).

## What changed from the original

The project began as a textbook BB84 demo. A revision (commit
`2a0335c`) replaced the original acceptance rule with the finite-block
pipeline above. [docs/EXPERIMENTS.md](docs/EXPERIMENTS.md) compares the two
over 32 seeds per scenario, with the original archived and re-run unchanged.
The comparison is between original and revised Python, as "original → revised":

| Pulses and channel | Accepted | Agreed output |
|---|---:|---:|
| 4,096, clean | 32 → 0 | 32 → 0 |
| 4,096, 16% flips | 1 → 0 | 0 → 0 |
| 4,096, 20% interception | 32 → 0 | 0 → 0 |
| 8,192, clean | 32 → 32 | 32 → 32 |
| 8,192, 1% flips | 32 → 13 | 18 → 13 |
| 8,192, 20% interception | 32 → 0 | 1 → 0 |

How to read it:

- **The original over-accepted.** With 20% interception its runs were
  accepted 32/32 times at both sizes, yet Alice and Bob agreed on 0/32 and
  1/32 of them. A key that is accepted and not shared is the failure that
  matters.
- **The revision rejects what it cannot support.** At 4,096 pulses even a
  clean channel is rejected 32/32, because the upper bound on the error rate
  (mean 11.60%) sits above the configured 11% threshold on finite evidence
  alone.
- **Rejection costs yield.** At 8,192 pulses with 1% flips the revision
  rejects 16/32 for insufficient modeled entropy and 3/32 for agreement
  failure after decoding.
- **Sampling is more accurate.** At 4,096 pulses the mean absolute QBER
  estimation error fell from 0.53 to 0.25 percentage points at 1% flips, and
  from 2.33 to 0.75 at 16% flips.

Further results (sensitivity to basis bias and failure parameters, exact
confidence-bound coverage, Qiskit comparison, and GF(2) Toeplitz hashing
speed) are in [docs/EXPERIMENTS.md](docs/EXPERIMENTS.md). For example, the
packed Toeplitz hash is 58–73× faster than the direct one at 1,024 to 8,192
input bits, at the cost of more transient memory.

## Quick start

From the repository root, create a Python 3.12 environment and start FastAPI.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
PYTHONPATH=backend python -m uvicorn main:app --reload
```

FastAPI serves interactive documentation at `http://localhost:8000/docs`. In
a separate terminal, start the dashboard:

```sh
cd frontend
npm ci
npm run dev
```

The dashboard runs at `http://localhost:5173` and uses the local API by
default. To enable the optional Qiskit backend and run the full test suite,
install the development dependencies and run the tests:

```sh
python -m pip install -r requirements.txt
PYTHONPATH=backend python -m pytest backend/tests
```

Try a single run from the command line:

```sh
curl -s http://localhost:8000/api/protocol/execute \
  -H 'Content-Type: application/json' \
  -d '{"key_length":64,"transmission_multiplier":128,"with_eavesdropper":true}'
```

The default run uses 8,192 transmissions for up to 256 requested bits. With
fewer transmissions, stronger confidence requirements, higher loss or a
heavily biased basis split, an otherwise noiseless run can reject.

## API

| Route | Purpose |
|---|---|
| `POST /api/protocol/execute` | Run one simulation; 200 for accepted and rejected runs, 422 for invalid input |
| `POST /api/protocol/batch` | Up to 100 runs and 1,000,000 total pulses; the list includes rejections |
| `GET /api/protocol/info` | Protocol and configuration overview |
| `GET /api/security/threshold` | Acceptance policy and illustrative mean QBERs |
| `POST /api/analyze/eavesdropper` | Noiseless expected QBER at each requested interception rate |
| `GET /api/health` | Health and Qiskit availability |

Key parameters for `execute`:

| Field | Default | Range |
|---|---:|---|
| `key_length` | 256 | 64–1,024 requested output bits |
| `transmission_multiplier` | 32 | 2–256, at most 65,536 pulses |
| `basis_z_probability` | 0.5 | strictly between 0 and 1 |
| `channel_error_rate` | 0 | 0–0.5 flip probability |
| `loss_rate` | 0 | 0–1 erasure probability |
| `with_eavesdropper` | false | intercept–resend on or off |
| `eavesdropper_intercept_rate` | 0.5 | 0–1 fraction of pulses |
| `parameter_failure`, `verification_failure`, `privacy_failure` | 1e-6, 1e-9, 1e-9 | 1e-15–0.1 each |

Rejected runs report a `security.rejection_reason` such as
`insufficient_sample`, `phase_error_limit` or `insufficient_entropy`. The
complete reference is in [docs/API.md](docs/API.md).

## Architecture

```
backend/
  core/
    bb84.py            protocol driver and result object
    qubit.py           ideal-qubit Python backend
    qiskit_qubit.py    Qiskit backend (optional)
    eavesdropper.py    intercept–resend model, expected QBER
    finite_key.py      phase-error bound, reconciliation, hashing, extraction
    key_budget.py      transmission and basis-split planner
  api/                 FastAPI routes and request/response models
  utils/               key formatting and statistics helpers
  tests/               133 test functions
frontend/              React + Vite dashboard
experiments/           reproducible comparison and benchmark scripts
docs/                  protocol, experiments, API, frontend, deployment
```

## Testing and experiments

The backend has 133 test functions across qubit models, the eavesdropper,
finite-key post-processing, both protocol backends and the API. Reproduce the
published comparison from the repository root:

```sh
python experiments/compare_protocols.py --legacy      # original implementation
python experiments/compare_protocols.py               # revised implementation
python experiments/benchmark_primitives.py coverage   # exact confidence-bound coverage
python experiments/benchmark_primitives.py hashing    # Toeplitz hashing speed
```

The scripts print JSON Lines. The optional Qiskit runs use `qiskit==2.2.3` and
`qiskit-aer==0.17.2`.

## Limits

- **Simulation only.** One process sees both parties' private data, and the
  deployed endpoints display accepted keys. Nothing here is a secure channel.
- **Ideal devices.** Qubits are ideal and the channel uses independent
  erasures and flips. Real optical systems also need characterization of
  basis-dependent loss, detector efficiency and dark counts.
- **Unauthenticated classical channel.** Real BB84 needs an authenticated
  classical channel, which is not implemented.
- **A QBER alone cannot attribute disturbance.** The `eavesdropper_detected`
  field is retained only as a deprecated false-valued field.
- **Descriptive benchmarks.** Timings in the experiments are single-machine
  medians and the comparisons use 32 seeds per scenario.

## Deployment

The dashboard deploys to Vercel and the API to Render
([render.yaml](render.yaml), [frontend/vercel.json](frontend/vercel.json)).
See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) and
[docs/FRONTEND.md](docs/FRONTEND.md).

## Documentation

- [Protocol, assumptions and research references](docs/PROTOCOL.md)
- [Reproducible baseline and revised experiments](docs/EXPERIMENTS.md)
- [API reference](docs/API.md)
- [Frontend](docs/FRONTEND.md) · [Deployment](docs/DEPLOYMENT.md)

## Attribution and license

Original project by **Lucky**, University of Wisconsin–Madison. Finite-key
post-processing and the experiments were added in later revisions.
Distributed under the MIT License.
