"""Cross-backend invariants for the ideal-channel simulator."""

from random import Random

import pytest

from core import BB84Protocol, QISKIT_AVAILABLE, QiskitBB84Protocol


IMPLEMENTATIONS = [BB84Protocol]
if QISKIT_AVAILABLE:
    IMPLEMENTATIONS.append(QiskitBB84Protocol)


@pytest.mark.parametrize("implementation", IMPLEMENTATIONS)
def test_rejection_exposes_no_keys(implementation):
    for options, execution, reason in [
        ({"loss_rate": 1}, {}, "insufficient_sample"),
        ({"transmission_multiplier": 2}, {}, "phase_error_limit"),
        ({}, {"with_eavesdropper": True, "eavesdropper_intercept_rate": 1}, "phase_error_limit"),
    ]:
        run = implementation(rng=Random(42), **options).execute(**execution)
        assert run.rejection_reason == reason
        assert run.final_key == run.bob_final_key == []
        assert not run.accepted
        assert run.final_key_length == 0
        if run.sample_size == 0:
            assert run.error_rate is None
            assert run.phase_error_upper is None


@pytest.mark.parametrize("implementation", IMPLEMENTATIONS)
def test_seeded_channel_and_key_invariants(implementation):
    for seed in range(12):
        run = implementation(
            key_length=64, transmission_multiplier=128, rng=Random(seed),
            channel_error_rate=seed / 1000, loss_rate=0.05,
        ).execute()
        assert run.total_sifted == run.z_key_bits + run.sample_size <= run.detected
        assert run.detected == sum(bit is not None for bit in run.bob_bits)
        assert run.checked_indices == [
            i for i, index in enumerate(run.matching_indices) if run.alice_bases[index] == "X"
        ]
        assert run.final_key == run.bob_final_key
        assert run.accepted == bool(run.final_key)
        assert run.final_key_length == len(run.final_key) <= min(64, run.extractable_bits)
        if run.accepted:
            assert run.phase_error_upper <= 0.11
            assert run.reconciliation_leakage > 0
            assert run.verification_bits == 30
        if seed == 0:
            assert run.final_key_length == 64


@pytest.mark.skipif(not QISKIT_AVAILABLE, reason="Qiskit unavailable")
def test_seeded_backends_produce_identical_channel_and_keys():
    options = dict(channel_error_rate=0.002, loss_rate=0.1, basis_z_probability=0.54)
    pure = BB84Protocol(rng=Random(4), **options).execute()
    circuit = QiskitBB84Protocol(rng=Random(4), **options).execute()
    assert pure.accepted
    assert (pure.alice_bits, pure.bob_bits, pure.final_key) == (
        circuit.alice_bits, circuit.bob_bits, circuit.final_key
    )


@pytest.mark.parametrize("options", [
    {"key_length": 0}, {"key_length": 3.5}, {"transmission_multiplier": True},
    {"basis_z_probability": 1}, {"basis_z_probability": float("nan")},
    {"channel_error_rate": 0.6}, {"loss_rate": -0.1}, {"parameter_failure": 0},
    {"privacy_failure": float("inf")}, {"verification_failure": 0.4},
])
def test_invalid_options(options):
    with pytest.raises(ValueError):
        BB84Protocol(**options)


def test_intercept_parameter_validated_even_when_disabled():
    with pytest.raises(ValueError):
        BB84Protocol().execute(eavesdropper_intercept_rate=float("nan"))
