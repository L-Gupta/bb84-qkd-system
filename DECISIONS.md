# Decisions

Important choices about how this project is built, and why. Append-only: never rewrite an old entry: add a new one
that supersedes it.

```
## ADR-001: <the decision in a few words>
Date: YYYY-MM-DD
Status: Proposed | Accepted | Superseded by ADR-NNN
Context: what forced a choice
Decision: what we chose
Alternatives considered: what lost, and why
Consequences: what this makes easier and harder
```

---

The entries below were reconstructed on 2026-12-23 from the code, comments and git history. "Not recorded"
means the reason was never written down.

## ADR-001: Reject a run unless every check passes
Date: 2026-12-06
Status: Accepted
Context: The first version accepted keys that the two sides did not share
Decision: Bound the error rate for the sample size, correct errors, verify, then shorten the key. Return no key if any step fails
Alternatives considered: The original threshold on the measured error rate, kept in git history for comparison
Consequences: Accepted keys match. Short or noisy runs are often rejected

## ADR-002: One protocol driver for both simulators
Date: 2026-12-06
Status: Accepted
Context: Python and Qiskit versions must give comparable results
Decision: `QiskitBB84Protocol` extends `BB84Protocol` and only replaces the measurement probabilities
Alternatives considered: Not recorded
Consequences: The same seed gives the same result in both

## ADR-003: Qiskit is optional
Date: 2026-10-19
Status: Accepted
Context: Not recorded
Decision: Leave it out of the production requirements and fall back to Python
Alternatives considered: Not recorded
Consequences: A small deployment. Tests need the full requirements

## ADR-004: The dashboard reaches the API through a Vercel rewrite
Date: 2026-10-19
Status: Accepted
Context: Not recorded
Decision: Forward `/api` to the Render service in `frontend/vercel.json`
Alternatives considered: Calling Render directly with CORS, still supported through `ALLOWED_ORIGINS`
Consequences: No CORS setup. The backend address is written into the file
