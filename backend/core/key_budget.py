"""Expected-count planning for a fresh, fixed-size simulated block."""

from dataclasses import dataclass
from itertools import chain
from math import ceil, floor, log2

from .finite_key import (
    DEFAULT_PARAMETER_FAILURE,
    DEFAULT_PRIVACY_FAILURE,
    DEFAULT_VERIFICATION_FAILURE,
    PHASE_ERROR_LIMIT,
    extractable_length,
    phase_error_upper,
    reconciliation_leakage,
    validate_failure,
)


@dataclass(frozen=True)
class BudgetForecast:
    transmissions: int
    additional_transmissions: int
    basis_z_probability: float
    x_test_bits: int
    z_key_bits: int
    phase_error_upper: float
    reconciliation_leakage: int
    extractable_bits: int


def forecast_budget(
    requested: int, *, channel_error_rate: float = 0, loss_rate: float = 0,
    intercept_rate: float = 0, current_transmissions: int = 0,
    max_transmissions: int = 65_536,
    parameter_failure: float = DEFAULT_PARAMETER_FAILURE,
    verification_failure: float = DEFAULT_VERIFICATION_FAILURE,
    privacy_failure: float = DEFAULT_PRIVACY_FAILURE,
) -> BudgetForecast | None:
    """Find the smallest feasible budget on the documented search grid.

    Expected counts and error rates are planning inputs. Reconciliation
    success and actual realized yields are outside this point forecast.
    """
    if requested < 1 or current_transmissions < 0 or max_transmissions < 1:
        raise ValueError("Invalid transmission or key budget")
    if not 0 <= channel_error_rate <= 0.5 or not 0 <= loss_rate <= 1:
        raise ValueError("Invalid channel probability")
    if not 0 <= intercept_rate <= 1:
        raise ValueError("Invalid intercept probability")
    for value in (parameter_failure, verification_failure, privacy_failure):
        validate_failure(value)
    qber = channel_error_rate + (1 - 2 * channel_error_rate) * intercept_rate / 4
    eta = 1 - loss_rate
    verification_bits = ceil(-log2(verification_failure))

    budgets = range(256, max_transmissions, 256)
    for transmissions in chain(budgets, (max_transmissions,)):
        best = None
        for basis in range(30, 81, 2):
            p_z = basis / 100
            n = floor(transmissions * eta * p_z**2)
            k = floor(transmissions * eta * (1 - p_z)**2)
            if not n or not k:
                continue
            errors = ceil(k * qber)
            bound = phase_error_upper(errors, k, n, parameter_failure)
            if bound > PHASE_ERROR_LIMIT:
                continue
            leakage = reconciliation_leakage(n, errors / k)
            bits = extractable_length(n, bound, leakage, verification_bits, privacy_failure)
            if bits < requested or (best is not None and bits <= best.extractable_bits):
                continue
            best = BudgetForecast(
                transmissions, max(0, transmissions - current_transmissions),
                p_z, k, n, bound, leakage, bits,
            )
        if best is not None:
            return best
    return None
