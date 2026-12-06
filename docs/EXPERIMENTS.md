# Reproducible finite-key simulation experiments

The original revision is `2a0335c1444d85bd2ffb2ece36fb77f4043fed42`. The benchmark archives only its backend in a temporary directory. It selects 64 target bits, changes the transmission count via the multiplier, and uses independent seeds `0…31` for Python and `0…5` for the smaller Qiskit comparison. Matching seed numbers identify trial indices. The revisions draw randomness in different orders, so their outcomes are separate samples. The Qiskit baseline uses genuine single-shot Aer jobs with a seeded simulator and one Aer thread.

Run from the repository root with Python 3.12. The optional Qiskit runs below use `qiskit==2.2.3` and `qiskit-aer==0.17.2`. The scripts print JSON Lines for further analysis.

```sh
python experiments/compare_protocols.py --legacy
python experiments/compare_protocols.py
python experiments/compare_protocols.py --legacy --backend qiskit --seeds 6
python experiments/compare_protocols.py --backend qiskit --seeds 6 \
  --cases small-clean original-size-clean original-size-intercept long-clean long-noise
python experiments/benchmark_primitives.py coverage
python experiments/benchmark_primitives.py hashing
```

The original implementation has no channel noise or loss controls. The experiment adds independent flips after its Bob measurement and independent erasures before estimating errors on the matching bits. This produces the same distributions for the comparison scenarios, without changing legacy sifting, sampling, acceptance, or extraction. For flip probability $f$ and interception fraction $r$, the expected observed QBER in either sifted basis is $f + (1 - 2f)r/4$. Unless specified, the basis probabilities are equal and each of the revised run's three failure parameters is $10^{-6}$.

## Protocol outcomes

Each pair of numbers compares the original and revised Python implementation. Acceptance counts the implementation's verdict and agreement counts all releases where Alice and Bob obtain the same bits. For the original, Bob's candidate is reconstructed by applying Alice's publicly indexed sample removal and truncation to Bob's sifted string. “Release on rejection” measures the fail-open defect separately.

| Pulses and channel | Expected QBER | Accepted | Release on rejection | Agreed output |
| --- | ---: | ---: | ---: | ---: |
| 128, clean | 0% | 32 → 0 | 0 → 0 | 32 → 0 |
| 1,024, clean | 0% | 32 → 0 | 0 → 0 | 32 → 0 |
| 4,096, clean | 0% | 32 → 0 | 0 → 0 | 32 → 0 |
| 4,096, 1% flips | 1% | 32 → 0 | 0 → 0 | 18 → 0 |
| 4,096, 16% flips | 16% | 1 → 0 | 31 → 0 | 0 → 0 |
| 4,096, 20% interception | 5% | 32 → 0 | 0 → 0 | 0 → 0 |
| 4,096, full interception | 25% | 0 → 0 | 32 → 0 | 0 → 0 |
| 4,096, 1% flips, 20% interception, 35% loss | 5.9% | 32 → 0 | 0 → 0 | 0 → 0 |
| 8,192, clean | 0% | 32 → 32 | 0 → 0 | 32 → 32 |
| 8,192, 1% flips | 1% | 32 → 13 | 0 → 0 | 18 → 13 |
| 8,192, 20% interception | 5% | 32 → 0 | 0 → 0 | 1 → 0 |
| 8,192, 1% flips, 20% interception, 35% loss | 5.9% | 32 → 0 | 0 → 0 | 1 → 0 |

With 16% flips, the original threshold accepted 1/32 runs above the 11% scenario threshold. The revision accepted 0/32. The clean 4,096-pulse scenario rejects 32/32 revised runs on finite evidence alone. Its mean upper bound is 11.60%, above the configured 11% cap even though every observed sample in that scenario contains zero errors. A nominal low QBER does not imply a run has sufficient evidence or entropy to release key material.

At 4,096 pulses the mean absolute QBER estimation error in percentage points changed from 0.53 to 0.25 at 1% flips, from 2.33 to 0.75 at 16% flips, and from 2.37 to 1.04 at full interception. The revision tested about 1,022 matched X-basis bits, versus about 205 pooled sample bits originally. With 35% loss the revised mean test count dropped to 663, widening the bound.

At 8,192 pulses with 1% flips, the revised run rejects 16/32 for insufficient modeled entropy and 3/32 for agreement failure after decoding. The mean output yield is 0.00317 verified simulated bits per pulse, including rejections. The original comparable agreement yield is 0.00439 bits per pulse, with 14/32 mismatched releases. In revised runs that attempted reconciliation, the mean transcript was 790 syndrome bits plus a 20-bit verification tag. Mean syndrome length divided by $n h_2(q_Z)$ was 5.00, where $q_Z$ is the actual Z-basis disagreement rate available to the benchmark. This overhead is a limitation of the small one-way decoder and the observed-QBER block-size rule. Small changes around 1% sampled QBER can trigger shorter blocks and consume the extraction budget.

## Sensitivity and planning

The following ablations hold the clean channel and the transmission count fixed at 8,192. Modeled extractable bits are averaged over all runs, with zero when the cap rejects a run. The requested 64-bit output cap applies after this calculation.

| Basis and failure settings | Mean X sample | Mean phase-error upper bound | Mean extractable bits | Accepted |
| --- | ---: | ---: | ---: | ---: |
| $p_Z=0.50$, all failure parameters $10^{-6}$ | 2,035 | 8.22% | 690 | 32/32 |
| $p_Z=0.70$, all failure parameters $10^{-6}$ | 727 | 10.56% | 1,069 | 31/32 |
| $p_Z=0.50$, all failure parameters $10^{-3}$ | 2,035 | 5.82% | 905 | 32/32 |
| $p_Z=0.50$, all failure parameters $10^{-12}$ | 2,035 | 11.63% | 0 | 0/32 |

Bias grows the key block but reduces the test block. Under these draws, the extra modeled bits did not increase the capped output and one run lost its key. Stricter parameters can make an otherwise noiseless block unusable.

For a 64-bit request with a 1,024-pulse budget, the default-parameter planner forecasts 4,608 total clean pulses, or 3,584 additional pulses in the budget for a fresh block. The recommended basis probability is $p_Z=0.52$ with 1,061 expected X bits, 1,246 Z bits, and a 253-bit modeled budget. At 1% flips the forecast is 6,144 pulses, $p_Z=0.54$, 1,300 X bits, 1,791 Z bits, and a 136-bit budget. For the combined noise, interception, and loss scenario above, the 65,536-pulse grid supplied no feasible candidate. These are expected-count projections. Realized sample counts can miss the cap and reconciliation can fail.

```sh
PYTHONPATH=backend python -c 'from core.key_budget import forecast_budget; print(forecast_budget(64, current_transmissions=1024)); print(forecast_budget(64, current_transmissions=1024, channel_error_rate=.01))'
```

## Confidence-bound coverage

The benchmark enumerates every possible fixed error count for each finite population, then weights each possible observed error count by its exact hypergeometric probability. Over five combinations ranging from a single test bit out of 20 to 480 test bits out of 512, the largest undercoverage was $1.57\times10^{-4}$ when $\epsilon_{PE}=10^{-3}$ and $8.96\times10^{-8}$ when $\epsilon_{PE}=10^{-6}$. The single-test-bit bound covered everything because it saturated at one. The calculation checks the sampling model directly. The protocol simulation does not measure the counterfactual X errors of its Z-key pulses.

## Qiskit comparison and resource costs

At 1,024 pulses all six clean baseline trials released agreeing strings. The revised Qiskit backend rejected all six for insufficient evidence. Full interception at the same size gave six rejected-but-released baseline trials, with zero agreements. The revised backend rejected all six and released zero keys. In the revised 8,192-pulse runs, all six clean trials and three of six trials at 1% flips released agreeing keys. Three noisy trials exhausted the modeled entropy budget.

These are descriptive single-machine medians taken on an Apple M5 with Python 3.12.16. Runtime includes tracing overhead and the simulator operation, excluding imports and construction. Memory is peak traced Python allocations. Native Aer and NumPy buffers are outside this measurement. The 1,024-pulse Qiskit comparison changes both the measurement implementation and acceptance, so the speedup mixes per-shot dispatch removal with a shorter post-processing path.

| Scenario | Original ms | Revised ms | Original KiB | Revised KiB |
| --- | ---: | ---: | ---: | ---: |
| Python, 8,192 clean pulses | 150.7 | 329.4 | 1,536.4 | 714.6 |
| Qiskit, 1,024 clean pulses | 3,511.2 | 41.3 | 2,827.2 | 69.1 |
| Qiskit, 1,024 full-intercept pulses | 4,600.1 | 33.0 | 5,614.0 | 105.6 |

The packed and direct GF(2) Toeplitz implementations agreed on all 24 seeded cases. The hashing timings exclude seed generation. Each dimension uses eight timed inputs and a separate traced execution for memory. Packing trades additional transient Python allocations for fewer Python-level operations. The direct reference streams matrix coefficients and does not materialize a dense matrix.

| Input → output bits | Direct ms | Packed ms | Speedup | Direct KiB | Packed KiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| 64 → 32 | 0.309 | 0.060 | 5.2× | 1.0 | 5.2 |
| 1,024 → 256 | 85.590 | 1.176 | 72.8× | 2.9 | 65.1 |
| 8,192 → 1,024 | 1,928.905 | 33.150 | 58.2× | 9.4 | 462.2 |
