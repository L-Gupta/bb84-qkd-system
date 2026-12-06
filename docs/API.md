# BB84 simulator API

FastAPI serves interactive schema and examples at `/docs`. The protocol routes prefer Qiskit when installed and otherwise use the Python backend. Both use the same channel and finite-block processing.

## Execute a run

`POST /api/protocol/execute` accepts the following JSON fields.

| Field | Default | Validation |
| --- | ---: | --- |
| `key_length` | 256 | 64–1,024 requested output bits |
| `transmission_multiplier` | 32 | Integer 2–256, with at most 65,536 pulses per run |
| `basis_z_probability` | 0.5 | Strictly between 0 and 1, independently applied by each party |
| `channel_error_rate` | 0 | 0–0.5 measurement flip probability |
| `loss_rate` | 0 | 0–1 independent transmission erasure probability |
| `with_eavesdropper` | false | Enable the intercept–resend model |
| `eavesdropper_intercept_rate` | 0.5 | 0–1 fraction of pulses targeted independently |
| `parameter_failure` | 1e-6 | 1e-15–0.1 sampling failure parameter |
| `verification_failure` | 1e-9 | 1e-15–0.1 unequal-string hash collision parameter |
| `privacy_failure` | 1e-9 | 1e-15–0.1 extraction margin parameter |

A normal accepted or rejected simulation returns HTTP 200. Invalid input returns HTTP 422. Accepted simulations have `success: true`, `security.accepted: true` and a nonempty `key` with binary, hexadecimal, and Base64 encodings. Read `key.length` for the bit length since the alternate encodings can contain padding. Key balance fields describe the displayed strings. They provide no security assessment.

Rejected simulations return `success: false` and `key: null`. Possible `security.rejection_reason` values are `insufficient_sample`, `insufficient_key_material`, `phase_error_limit`, `insufficient_entropy`, and `reconciliation_failed`.

`security.qber` is the observed X-basis percentage or null when X is empty. `security.phase_error_upper` is a percentage or null when either basis partition is empty. `z_key_bits` counts the matched Z candidates, and `extractable_bits` reports the model budget, which can be positive on a reconciliation failure. `reconciliation_leakage` and `verification_bits` count disclosures actually made. The power of the tests and the assumptions behind the independent failure parameters are described in the [protocol notes](PROTOCOL.md).

`security.is_secure` is a deprecated acceptance alias. `security.eavesdropper_detected` is retained as a deprecated false-valued field. Simulated disturbance cannot be attributed to interception by QBER alone. `information_theory.secure_key_rate` is a legacy field reporting actual demonstration output per transmission as a percentage. `information_theory.expected_final_bits` aliases the model budget.

```sh
curl -s http://localhost:8000/api/protocol/execute \
  -H 'Content-Type: application/json' \
  -d '{"key_length":64,"transmission_multiplier":128,"loss_rate":1}'
```

## Batch and reference routes

| Route | Behavior |
| --- | --- |
| `POST /api/protocol/batch` | Takes `runs` (1–100), `config` (execution parameters), and allows up to 1,000,000 total pulses. The result list includes rejected simulations. Batch counts distinguish accepted and failed runs. The QBER aggregate excludes missing samples and is null if none was observed. |
| `GET /api/protocol/info` | Protocol and configuration overview |
| `GET /api/security/threshold` | Phase-error acceptance policy and illustrative mean QBERs |
| `POST /api/analyze/eavesdropper` | Noiseless expected QBER at each requested `intercept_rates` value. The returned nominal crossing is a comparison of means. |
| `GET /api/health` | Health and Qiskit availability |
