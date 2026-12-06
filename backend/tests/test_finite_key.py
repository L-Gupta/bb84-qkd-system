"""Reference checks for sampling, reconciliation and extraction."""

from collections import Counter
from itertools import combinations, product
from random import Random

import pytest

from core import finite_key
from core.key_budget import forecast_budget


def test_published_toeplitz_vector():
    bits = list(map(int, "10110110"))
    seed = list(map(int, "11001101001"))
    assert finite_key.toeplitz_hash(bits, seed, 4) == [1, 1, 1, 0]


def test_random_toeplitz_reference_and_linear_universality():
    rng = Random(31)
    for _ in range(60):
        n, m = rng.randint(1, 128), rng.randint(1, 80)
        bits = [rng.getrandbits(1) for _ in range(n)]
        seed = [rng.getrandbits(1) for _ in range(n + m - 1)]
        expected = [
            sum(bit * seed[m - 1 - row + col] for col, bit in enumerate(bits)) % 2
            for row in range(m)
        ]
        assert finite_key.toeplitz_hash(bits, seed, m) == expected
    seeds = list(product((0, 1), repeat=4))
    for bits in list(product((0, 1), repeat=3))[1:]:
        outcomes = Counter(tuple(finite_key.toeplitz_hash(bits, seed, 2)) for seed in seeds)
        assert list(outcomes.values()) == [4] * 4


def test_bound_coverage_for_all_small_fixed_populations():
    total, sample, epsilon = 12, 5, 0.1
    outcomes = list(combinations(range(total), sample))
    for errors in range(total + 1):
        misses = 0
        for sampled in outcomes:
            observed = sum(index < errors for index in sampled)
            upper = finite_key.phase_error_upper(observed, sample, total - sample, epsilon)
            misses += (errors - observed) / (total - sample) > upper
        assert misses / len(outcomes) <= epsilon


def test_tiny_sample_does_not_imply_no_phase_errors():
    assert finite_key.phase_error_upper(0, 1, 100, 1e-6) == 1
    with pytest.raises(ValueError):
        finite_key.phase_error_upper(0, 0, 200, 1e-6)


def run_postprocess(alice, bob, tested=3000, **kwargs):
    options = dict(requested=128, parameter_failure=1e-6, verification_failure=1e-9,
                   privacy_failure=1e-9, rng=Random(1))
    options.update(kwargs)
    return finite_key.postprocess(alice, bob, 0, tested, **options)


def test_postprocessing_missing_and_malformed_inputs():
    assert run_postprocess([], [], tested=0).rejection_reason == "insufficient_sample"
    assert run_postprocess([], []).rejection_reason == "insufficient_key_material"
    with pytest.raises(ValueError):
        run_postprocess([0], [])
    with pytest.raises(ValueError):
        run_postprocess([2], [2])
    with pytest.raises(ValueError):
        finite_key.toeplitz_hash([0, 1], [1], 2)


def test_entropy_budget_limits_output():
    assert finite_key.extractable_length(100, 0, 40, 30, 1e-9) == 0
    alice = [0] * 1000
    rejected = finite_key.postprocess(alice, alice, 120, 10_000, 128, 1e-6, 1e-9, 1e-9, Random(1))
    assert rejected.rejection_reason == "insufficient_entropy"
    assert rejected.alice_key == rejected.bob_key == []
    result = run_postprocess(alice, alice, requested=2000)
    assert 0 < len(result.alice_key) == result.extractable_bits < 1000


def test_reconciliation_corrects_single_error_and_counts_syndromes():
    alice = [1] * 500
    bob = alice.copy()
    bob[143] ^= 1
    corrected, disclosed = finite_key.reconcile(alice, bob, 0, Random(51))
    assert corrected == alice
    assert bob[143] == 0
    assert disclosed == finite_key.reconciliation_leakage(len(alice), 0)


def test_unreconciled_inputs_fail_even_on_verification_collision(monkeypatch):
    alice, bob = [0] * 2000, [1] * 2000
    monkeypatch.setattr(finite_key, "toeplitz_hash", lambda bits, seed, length: [0] * length)
    result = run_postprocess(alice, bob)
    assert result.rejection_reason == "reconciliation_failed"
    assert result.alice_key == result.bob_key == []


def test_planner_reports_budget_with_no_yield_under_full_loss():
    assert forecast_budget(128, loss_rate=1) is None
    assert forecast_budget(128, intercept_rate=1) is None
    plan = forecast_budget(128, current_transmissions=1024)
    assert plan.extractable_bits >= 128
    assert plan.additional_transmissions == plan.transmissions - 1024
    assert plan.phase_error_upper <= finite_key.PHASE_ERROR_LIMIT
