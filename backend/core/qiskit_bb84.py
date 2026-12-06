"""Use Qiskit circuits to calculate ideal measurement probabilities."""

from functools import lru_cache

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from .bb84 import BB84Protocol, BB84Result
from .qubit import BasisType

QiskitBB84Result = BB84Result


@lru_cache(maxsize=8)
def _probability_one(bit: int, prepared: BasisType, measured: BasisType) -> float:
    circuit = QuantumCircuit(1)
    if bit:
        circuit.x(0)
    if prepared == "X":
        circuit.h(0)
    if measured == "X":
        circuit.h(0)
    probability = float(Statevector.from_instruction(circuit).probabilities()[1])
    # Remove floating-point roundoff around the ideal probabilities.
    return round(2 * probability) / 2


class QiskitBB84Protocol(BB84Protocol):
    """Share the channel and post-processing, using Qiskit for Born probabilities."""

    implementation = "Qiskit"

    def _probability_one(self, bit: int, prepared: BasisType, measured: BasisType) -> float:
        return _probability_one(bit, prepared, measured)
