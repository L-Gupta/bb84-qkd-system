"""Ideal-qubit BB84 channel and shared finite-block protocol execution."""

from dataclasses import dataclass
from math import isfinite
from random import Random, SystemRandom

from .eavesdropper import Eavesdropper
from .finite_key import (
    DEFAULT_PARAMETER_FAILURE,
    DEFAULT_PRIVACY_FAILURE,
    DEFAULT_VERIFICATION_FAILURE,
    PHASE_ERROR_LIMIT,
    postprocess,
    validate_failure,
)
from .qubit import BasisType


@dataclass
class BB84Result:
    """Simulator diagnostics, including private data from both parties."""

    alice_bits: list[int]
    alice_bases: list[BasisType]
    bob_bits: list[int | None]
    bob_bases: list[BasisType]
    sifted_alice_bits: list[int]
    sifted_bob_bits: list[int]
    matching_indices: list[int]
    error_rate: float | None
    errors_found: int
    checked_indices: list[int]
    sample_size: int
    accepted: bool
    final_key: list[int]
    bob_final_key: list[int]
    total_transmitted: int
    total_sifted: int
    final_key_length: int
    sifting_efficiency: float
    eavesdropper_present: bool
    eavesdropper_stats: dict | None
    phase_error_upper: float | None
    extractable_bits: int
    reconciliation_leakage: int
    verification_bits: int
    rejection_reason: str | None
    z_key_bits: int
    detected: int
    implementation: str

    @property
    def is_secure(self) -> bool:
        """Legacy alias for simulator acceptance."""
        return self.accepted


class BB84Protocol:
    """Simulate ideal preparation, intercept–resend, measurement and sifting."""

    implementation = "Python"
    qber_threshold = PHASE_ERROR_LIMIT

    def __init__(
        self, key_length: int = 256, transmission_multiplier: int = 32, *,
        basis_z_probability: float = 0.5, channel_error_rate: float = 0.0,
        loss_rate: float = 0.0, parameter_failure: float = DEFAULT_PARAMETER_FAILURE,
        verification_failure: float = DEFAULT_VERIFICATION_FAILURE,
        privacy_failure: float = DEFAULT_PRIVACY_FAILURE, rng: Random | None = None,
    ):
        if type(key_length) is not int or key_length < 1:
            raise ValueError("Key length must be a positive integer")
        if type(transmission_multiplier) is not int or transmission_multiplier < 2:
            raise ValueError("Transmission multiplier must be an integer of at least 2")
        if not 0 < basis_z_probability < 1:
            raise ValueError("Basis probability must be strictly between 0 and 1")
        if not 0 <= channel_error_rate <= 0.5 or not 0 <= loss_rate <= 1:
            raise ValueError("Channel error must be in [0, 0.5] and loss in [0, 1]")
        for value in (parameter_failure, verification_failure, privacy_failure):
            validate_failure(value)
        self.key_length = key_length
        self.transmission_multiplier = transmission_multiplier
        self.basis_z_probability = basis_z_probability
        self.channel_error_rate = channel_error_rate
        self.loss_rate = loss_rate
        self.parameter_failure = parameter_failure
        self.verification_failure = verification_failure
        self.privacy_failure = privacy_failure
        self.rng = rng if rng is not None else SystemRandom()

    def _basis(self) -> BasisType:
        return "Z" if self.rng.random() < self.basis_z_probability else "X"

    def _probability_one(self, bit: int, prepared: BasisType, measured: BasisType) -> float:
        return float(bit) if prepared == measured else 0.5

    def _measure(self, bit: int, prepared: BasisType, measured: BasisType) -> int:
        return int(self.rng.random() < self._probability_one(bit, prepared, measured))

    def execute(
        self, with_eavesdropper: bool = False, eavesdropper_intercept_rate: float = 0.5,
    ) -> BB84Result:
        if not isfinite(eavesdropper_intercept_rate) or not 0 <= eavesdropper_intercept_rate <= 1:
            raise ValueError("Intercept probability must be in [0, 1]")
        total = self.key_length * self.transmission_multiplier
        alice_bits = [self.rng.getrandbits(1) for _ in range(total)]
        alice_bases = [self._basis() for _ in range(total)]
        bob_bases = [self._basis() for _ in range(total)]
        eve = Eavesdropper(eavesdropper_intercept_rate) if with_eavesdropper else None
        bob_bits = []
        sifted_alice = []
        sifted_bob = []
        matching = []
        checked = []
        key_alice = []
        key_bob = []
        errors = 0
        detected = 0
        for index, (bit, prepared, measured) in enumerate(zip(alice_bits, alice_bases, bob_bases)):
            sent_bit, sent_basis = bit, prepared
            if eve is not None and self.rng.random() < eavesdropper_intercept_rate:
                sent_basis = "Z" if self.rng.getrandbits(1) else "X"
                sent_bit = self._measure(bit, prepared, sent_basis)
                eve.record_interception(index, sent_basis, sent_bit)
            if self.rng.random() < self.loss_rate:
                bob_bits.append(None)
                continue
            detected += 1
            observed = self._measure(sent_bit, sent_basis, measured)
            observed ^= int(self.rng.random() < self.channel_error_rate)
            bob_bits.append(observed)
            if prepared != measured:
                continue
            if prepared == "X":
                checked.append(len(matching))
                errors += bit != observed
            else:
                key_alice.append(bit)
                key_bob.append(observed)
            matching.append(index)
            sifted_alice.append(bit)
            sifted_bob.append(observed)

        post = postprocess(
            key_alice, key_bob, errors, len(checked), self.key_length,
            self.parameter_failure, self.verification_failure, self.privacy_failure, self.rng,
        )
        return BB84Result(
            alice_bits=alice_bits, alice_bases=alice_bases, bob_bits=bob_bits,
            bob_bases=bob_bases, sifted_alice_bits=sifted_alice, sifted_bob_bits=sifted_bob,
            matching_indices=matching, error_rate=errors / len(checked) if checked else None,
            errors_found=errors, checked_indices=checked, sample_size=len(checked),
            accepted=bool(post.alice_key), final_key=post.alice_key, bob_final_key=post.bob_key,
            total_transmitted=total, total_sifted=len(matching),
            final_key_length=len(post.alice_key), sifting_efficiency=100 * len(matching) / total,
            eavesdropper_present=with_eavesdropper,
            eavesdropper_stats=eve.get_statistics() if eve is not None else None,
            phase_error_upper=post.phase_error_upper, extractable_bits=post.extractable_bits,
            reconciliation_leakage=post.reconciliation_leakage,
            verification_bits=post.verification_bits, rejection_reason=post.rejection_reason,
            z_key_bits=len(key_alice), detected=detected, implementation=self.implementation,
        )


# Utility functions
def bits_to_hex(bits: list[int]) -> str:
    """
    Convert a list of bits to hexadecimal string.
    
    Args:
        bits: List of 0s and 1s
        
    Returns:
        Hexadecimal string representation
    """
    hex_string = ""
    
    # Process in chunks of 4 bits
    for i in range(0, len(bits), 4):
        chunk = bits[i:i+4]
        
        # Pad last chunk if necessary
        while len(chunk) < 4:
            chunk.append(0)
        
        # Convert to hex digit
        value = chunk[0] * 8 + chunk[1] * 4 + chunk[2] * 2 + chunk[3]
        hex_string += format(value, 'X')
    
    return hex_string


def bits_to_string(bits: list[int]) -> str:
    """
    Convert a list of bits to a binary string.
    
    Args:
        bits: List of 0s and 1s
        
    Returns:
        Binary string (e.g., "10110101")
    """
    return ''.join(str(bit) for bit in bits)
