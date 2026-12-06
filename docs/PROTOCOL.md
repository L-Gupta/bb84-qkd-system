# Finite-block BB84 simulation

## Channel and basis sifting

Alice encodes independent uniform bits in ideal single-qubit Z or X states. Alice and Bob choose bases independently with the same configured probability pZ. Eve optionally measures a fraction a of pulses in an independently uniform basis and resends the measured state. Bob's measurement is then subject to independent symmetric flips of probability p. Pulses are erased independently with probability L. With η = 1−L and N launched pulses, expected matched counts are NηpZ² for Z and Nη(1−pZ)² for X. The expected QBER in either matched basis is p + (1−2p)a/4. Loss changes counts without changing this conditional mean. The Python backend evaluates the ideal measurement rule and Qiskit computes the same eight preparation/measurement probabilities with single-qubit gates and a cached statevector calculation. Both use the same sampled channel and post-processing. [Efficient BB84 and biased testing](https://arxiv.org/abs/quant-ph/9803007).

Matched X outcomes are disclosed and kept out of the key. Matched Z outcomes remain candidates. In the ideal virtual-measurement argument, phase errors for Z candidates correspond to the outcomes that would have differed if both parties had measured those rounds in X. Uniform sampling of the virtual X-error population, conditional on matched counts, depends on independent basis assignment, basis-independent detections, and ideal preparation and measurement. A measured Z bit error is a different observable from a virtual Z phase error. [Finite-key analysis](https://www.nature.com/articles/ncomms1631) · [Explicit device assumptions and proof](https://arxiv.org/abs/1506.08458).

## Parameter estimation and acceptance

Let k be the number of matched X rounds, n the number of matched Z rounds, x the X disagreements, and εPE the one-sided sampling failure probability. Reject if either partition is empty. For a fixed binary population with a uniform size-k subset, the Serfling bound used is

```text
qX = x / k
μ  = sqrt(((n+k)/(2kn)) × (1 + 1/max(n,k)) × ln(1/εPE))
φU = min(1, qX + μ)
Pr[remainder error fraction > φU] ≤ εPE
```

Apply Serfling to either the complement's mean minus the population mean, or the population mean minus the test mean. Rescaling by the corresponding partition proportion gives factors 1+1/n and 1+1/k, respectively. The implementation selects the smaller factor using the sizes alone. The event is unconditional over the uniform partition for fixed counts. It is not a posterior probability given an accepted run. The simulator rejects if φU exceeds 0.11. This is a conservative acceptance policy motivated by the approximately 11% symmetric, asymptotic one-way BB84 benchmark where 1−2h₂(q) crosses zero. Finite-block acceptance also depends on actual leakage and extraction margins. [Serfling bounds and finite-population corrections](https://arxiv.org/abs/1309.4029) · [Tight finite-key BB84](https://arxiv.org/abs/1103.4130).

## Reconciliation, verification, and extraction

1. Alice sends fixed-width shortened Hamming syndromes over four independently shuffled partitions of her candidate string. The schedule uses the public X QBER and candidate count. Each block of b bits transmits ceil(log₂(b+1)) syndrome bits, including a shortened tail. Bob uses the syndrome difference to locate a presumed single error. His intermediate decisions stay local. The four-pass schedule can miscorrect blocks containing multiple errors and can reject even when the parameter bound passes.
2. Alice sends a t-bit universal₂ Toeplitz tag, with t = ceil(log₂(1/εver)), under a fresh independent public seed. A fixed unequal pair collides with probability at most 2⁻ᵗ under uniform seeding. The simulator additionally checks the two private strings internally and rejects on mismatch. The private check requires the centralized simulator. It is outside the modeled public transcript.
3. The simulated key budget is max(0, floor(n(1−h₂(φU))) − leakEC − t − ceil(2log₂(1/εPA))). The model treats the binary-entropy term as its ideal-device entropy budget and charges every transmitted syndrome and verification bit. X sample bits are excluded from n. If the budget is positive and verification passes, independently hash both reconciled strings to the lesser of the requested length and model budget. Bit-packed Toeplitz multiplication uses GF(2) dot products with integer shifts and population counts. The public seed is independently uniform by construction in the modeled random experiment. The authentication of public announcements is assumed in the model.

The privacy margin is motivated by the quantum leftover hash lemma for a justified conditional smooth min-entropy bound. εPE, εver, and εPA are separately reported. A full security proof must propagate sampling failure into quantum smoothing, handle abort and the classical transcript, and include authentication and device failure terms. This repository reports model budgets and empirical agreement, with no end-to-end composable guarantee. [Finite-key entropy and correctness terms](https://www.nature.com/articles/ncomms1631) · [Quantum leftover hashing](https://arxiv.org/abs/1002.2436) · [Toeplitz matrix example in a QKD network review](https://doi.org/10.1140/epjs/s11734-026-02316-9).

## Alternatives evaluated

| Method | Guarantee or use | Practical trade-off |
| --- | --- | --- |
| Asymptotic QBER and entropy rates | Long-block rate under a specified ideal-device and channel model | Cheap reference calculation. Short blocks need sampling and classical disclosure terms. [Finite-key BB84](https://arxiv.org/abs/1103.4130) |
| Serfling / exact hypergeometric inversion | One-sided sampling without replacement for a fixed finite population | Serfling uses constant work after counting. Inverting hypergeometric tails can tighten low-error, short-block estimates and requires numerically reliable tail evaluation. [Exact sampling bounds for practical BB84](https://doi.org/10.1088/1367-2630/14/9/093014) |
| One-way shortened Hamming blocks | Correct a single error per block with fixed transcript width | Small and dependency-free. Multi-error blocks can be miscorrected, with agreement enforced by verification. |
| Cascade | Iterative parity comparisons and searches can efficiently correct realistic errors | Interactive latency and transcript accounting matter. Both communication directions can disclose information. [Cascade leakage analysis](https://doi.org/10.1103/PhysRevApplied.20.064040) |
| LDPC reconciliation | One-way syndrome and iterative decoding, with adaptable effective code rates | Better suited to large blocks and throughput, with code-design, rate-matching and convergence costs. Finite-block coding also imposes a minimum leakage for a target reliability. [Rate-adaptive LDPC](https://arxiv.org/abs/1007.0904) · [Finite one-way limits](https://arxiv.org/abs/1401.5194) |
| Universal₂ hashing and authenticated discussion | Extraction with a fresh seed and a justified entropy bound. Information-theoretic authentication can use keyed universal hashing and fresh masking material. | Toeplitz needs n+ℓ−1 seed bits and allows simple packed operations. Wegman–Carter authentication needs an initial shared credential and separate accounting for tag failure, key consumption, and any recycling. [Quantum leftover hashing](https://arxiv.org/abs/1002.2436) · [Wegman–Carter authentication](https://doi.org/10.1016/0022-0000(81)90033-7) |
| Entropy accumulation for characterized devices | Finite-key bounds using a characterized device model and explicit entropy tradeoff functions subject to the proof's assumptions | Extends the research scope beyond this ideal-qubit Bernoulli channel. Requires validated models and numerical optimization. [George et al.](https://doi.org/10.22331/q-2025-12-12-1941) |

## Budget planner

The search tests fresh fixed block lengths in increments of 256 pulses plus the supplied cap, and pZ values from 0.30 to 0.80 in steps of 0.02. It floors expected counts, rounds expected X errors up, and runs the same phase-error, disclosure and extraction calculations. It selects the first feasible length on the grid, breaking ties by extractable bits. Additional transmissions express a difference between planning budgets. A run at that budget still draws its own basis, loss and error outcomes, and must pass verification. Using the planner after observing a block is suitable for choosing a fresh independent block. Pooling repeated attempts or choosing an observation stopping rule would require separate failure accounting.

```python
from core.key_budget import forecast_budget

forecast = forecast_budget(64, channel_error_rate=0.01, current_transmissions=1024)
print(forecast)
```

## Implementation boundaries

The deployed endpoints show demonstration keys, and the Python result object exposes private Alice and Bob diagnostic arrays. Default core randomness uses the operating system through `SystemRandom`. Passing a seeded `random.Random` gives reproducible traces and makes all experimental seeds and outcomes predictable. The public API does not accept a random seed. The standalone teaching helpers and historical `raw.py` prototype predate this execution path.

The channel uses independent erasures and flips with ideal qubits. Real optical systems need characterization of basis-dependent loss, detector efficiency and dark counts, multiphoton emissions, timing and side channels, and potentially decoy-state analysis. Authentication, transcript protection, key storage and delivery, and network trust boundaries belong to a deployment design. [Practical optical QKD model](https://doi.org/10.1103/PhysRevA.72.012326) · [Practical quantum key distribution networks](https://doi.org/10.1140/epjs/s11734-026-02316-9).
