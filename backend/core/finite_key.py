"""Finite-block post-processing for the ideal-device BB84 simulation."""

from dataclasses import dataclass, field
from math import ceil, floor, isfinite, log, log2, sqrt
from random import Random

PHASE_ERROR_LIMIT = 0.11
DEFAULT_PARAMETER_FAILURE = 1e-6
DEFAULT_VERIFICATION_FAILURE = 1e-9
DEFAULT_PRIVACY_FAILURE = 1e-9


def validate_failure(value: float) -> None:
    if not isfinite(value) or not 1e-15 <= value <= 0.1:
        raise ValueError("Failure probability must be between 1e-15 and 0.1")


def phase_error_upper(errors: int, tested: int, remaining: int, failure: float) -> float:
    """One-sided Serfling upper bound for the untested fraction.

    Either partition can serve as the uniform sample in the Serfling
    inequality. Choose the tighter prefactor deterministically from sizes.
    """
    validate_failure(failure)
    if tested < 1 or remaining < 1 or not 0 <= errors <= tested:
        raise ValueError("Need two nonempty partitions and a valid error count")
    total = tested + remaining
    correction = 1 + 1 / max(tested, remaining)
    margin = sqrt(total * correction * -log(failure) / (2 * tested * remaining))
    return min(1.0, errors / tested + margin)


def _binary_entropy(q: float) -> float:
    if not 0 <= q <= 0.5:
        raise ValueError("Entropy bound is only monotone on [0, 0.5]")
    if q == 0:
        return 0.0
    return -q * log2(q) - (1 - q) * log2(1 - q)


def extractable_length(
    size: int, phase_bound: float, reconciliation_bits: int,
    verification_bits: int, privacy_failure: float,
) -> int:
    validate_failure(privacy_failure)
    if min(size, reconciliation_bits, verification_bits) < 0:
        raise ValueError("Bit counts must be nonnegative")
    privacy_margin = ceil(-2 * log2(privacy_failure))
    return max(0, floor(size * (1 - _binary_entropy(phase_bound)))
               - reconciliation_bits - verification_bits - privacy_margin)


def _pack(bits: list[int]) -> int:
    if any(bit not in (0, 1) for bit in bits):
        raise ValueError("Expected binary bits")
    return int("".join(str(int(bit)) for bit in reversed(bits)) or "0", 2)


def toeplitz_hash(bits: list[int], seed: list[int], output_length: int) -> list[int]:
    """Multiply T[row, col] = seed[output_length - 1 - row + col] over GF(2)."""
    if not bits or output_length < 1 or len(seed) != len(bits) + output_length - 1:
        raise ValueError("Invalid Toeplitz dimensions")
    packed_input = _pack(bits)
    packed_seed = _pack(seed)
    return [
        ((packed_seed >> offset) & packed_input).bit_count() & 1
        for offset in reversed(range(output_length))
    ]


def _block_size(qber: float) -> int:
    if qber > 0.01:
        return 31
    if qber > 0.002:
        return 63
    return 127


RECONCILIATION_PASSES = 4


def reconciliation_leakage(size: int, tested_qber: float) -> int:
    block_size = _block_size(tested_qber)
    blocks, tail = divmod(size, block_size)
    return RECONCILIATION_PASSES * (blocks * block_size.bit_length() + tail.bit_length())


def _syndrome(bits: list[int], block: list[int]) -> int:
    syndrome = 0
    for column, index in enumerate(block, 1):
        if bits[index]:
            syndrome ^= column
    return syndrome


def reconcile(
    alice: list[int], bob: list[int], tested_qber: float, rng: Random,
) -> tuple[list[int], int]:
    """Fixed-length, one-way shortened Hamming syndromes on public permutations.

    Bob's correction positions stay local. The schedule depends only on
    public sample statistics, dimensions and fresh independent permutations.
    """
    if len(alice) != len(bob):
        raise ValueError("Candidate strings must have equal length")
    corrected = bob.copy()
    block_size = _block_size(tested_qber)
    indices = list(range(len(alice)))
    published = 0
    for _ in range(RECONCILIATION_PASSES):
        rng.shuffle(indices)
        for start in range(0, len(indices), block_size):
            block = indices[start:start + block_size]
            alice_syndrome = _syndrome(alice, block)
            published += len(block).bit_length()
            difference = alice_syndrome ^ _syndrome(corrected, block)
            if 1 <= difference <= len(block):
                corrected[block[difference - 1]] ^= 1
    return corrected, published


@dataclass
class Postprocessing:
    phase_error_upper: float | None = None
    extractable_bits: int = 0
    reconciliation_leakage: int = 0
    verification_bits: int = 0
    rejection_reason: str | None = None
    alice_key: list[int] = field(default_factory=list)
    bob_key: list[int] = field(default_factory=list)


def postprocess(
    alice: list[int], bob: list[int], errors: int, tested: int, requested: int,
    parameter_failure: float, verification_failure: float, privacy_failure: float,
    rng: Random,
) -> Postprocessing:
    """Release independently hashed keys only after all acceptance checks."""
    for value in (parameter_failure, verification_failure, privacy_failure):
        validate_failure(value)
    if requested < 1 or tested < 0 or not 0 <= errors <= tested:
        raise ValueError("Invalid request or test counts")
    if len(alice) != len(bob):
        raise ValueError("Candidate strings must have equal length")
    if any(bit not in (0, 1) for bits in (alice, bob) for bit in bits):
        raise ValueError("Candidate strings must be binary")
    result = Postprocessing()
    if not tested:
        result.rejection_reason = "insufficient_sample"
        return result
    if not alice:
        result.rejection_reason = "insufficient_key_material"
        return result
    bound = phase_error_upper(errors, tested, len(alice), parameter_failure)
    result.phase_error_upper = bound
    if bound > PHASE_ERROR_LIMIT:
        result.rejection_reason = "phase_error_limit"
        return result

    qber = errors / tested
    verification_bits = ceil(-log2(verification_failure))
    planned_leakage = reconciliation_leakage(len(alice), qber)
    result.extractable_bits = extractable_length(
        len(alice), bound, planned_leakage, verification_bits, privacy_failure
    )
    if not result.extractable_bits:
        result.rejection_reason = "insufficient_entropy"
        return result

    corrected, result.reconciliation_leakage = reconcile(alice, bob, qber, rng)
    result.verification_bits = verification_bits
    seed = [rng.getrandbits(1) for _ in range(len(alice) + verification_bits - 1)]
    alice_tag = toeplitz_hash(alice, seed, verification_bits)
    bob_tag = toeplitz_hash(corrected, seed, verification_bits)
    # The simulator sees both private strings and can additionally assert
    # agreement even on a verification collision. No raw comparison is
    # part of the modeled public transcript.
    if alice_tag != bob_tag or alice != corrected:
        result.rejection_reason = "reconciliation_failed"
        return result

    length = min(requested, result.extractable_bits)
    seed = [rng.getrandbits(1) for _ in range(len(alice) + length - 1)]
    result.alice_key = toeplitz_hash(alice, seed, length)
    result.bob_key = toeplitz_hash(corrected, seed, length)
    return result
