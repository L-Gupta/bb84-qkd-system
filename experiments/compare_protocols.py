"""Compare the BB84 simulator with the original implementation on seeded channels."""

import argparse
from dataclasses import dataclass
import io
import json
import math
from pathlib import Path
import random
from statistics import mean, median
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter
import tracemalloc
from zipfile import ZipFile


BASELINE = "2a0335c1444d85bd2ffb2ece36fb77f4043fed42"
ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Case:
    pulses: int
    flip: float = 0.0
    intercept: float = 0.0
    loss: float = 0.0
    basis_z: float = 0.5
    epsilon: float = 1e-6

    @property
    def expected_qber(self):
        intercept_qber = self.intercept / 4
        return intercept_qber + self.flip - 2 * intercept_qber * self.flip


CASES = {
    "small-clean": Case(128),
    "original-size-clean": Case(1024),
    "original-size-intercept": Case(1024, intercept=1.0),
    "clean": Case(4096),
    "low-noise": Case(4096, flip=0.01),
    "high-noise": Case(4096, flip=0.16),
    "partial-intercept": Case(4096, intercept=0.2),
    "full-intercept": Case(4096, intercept=1.0),
    "mixed-loss": Case(4096, flip=0.01, intercept=0.2, loss=0.35),
    "long-clean": Case(8192),
    "long-biased": Case(8192, basis_z=0.7),
    "long-loose": Case(8192, epsilon=1e-3),
    "long-strict": Case(8192, epsilon=1e-12),
    "long-noise": Case(8192, flip=0.01),
    "long-intercept": Case(8192, intercept=0.2),
    "long-mixed": Case(8192, flip=0.01, intercept=0.2, loss=0.35),
}
LEGACY_CASES = tuple(name for name, case in CASES.items() if case.basis_z == 0.5 and case.epsilon == 1e-6)


def seed_aer():
    from core import qiskit_qubit

    original = qiskit_qubit.AerSimulator
    aer_rng = random.Random()

    class SeededAer(original):
        def __init__(self):
            super().__init__(max_parallel_threads=1)

        def run(self, *args, **kwargs):
            return super().run(*args, seed_simulator=aer_rng.getrandbits(31), **kwargs)

    qiskit_qubit.AerSimulator = SeededAer
    return aer_rng


def trial(protocol_class, case, seed, legacy, aer_rng):
    requested_bits = 64
    multiplier = case.pulses // requested_bits
    if legacy:
        random.seed(seed)
        if aer_rng is not None:
            aer_rng.seed(seed)
        channel_rng = random.Random(seed ^ 0xDECAFBAD)

        class ChannelProtocol(protocol_class):
            def _bob_measure(self, qubits):
                bits, bases = super()._bob_measure(qubits)
                return [bit ^ (channel_rng.random() < case.flip) for bit in bits], bases

            def _basis_sifting(self, *args):
                alice, bob, indices = super()._basis_sifting(*args)
                retained = [
                    (a, b, index)
                    for a, b, index in zip(alice, bob, indices)
                    if channel_rng.random() >= case.loss
                ]
                return tuple([item[column] for item in retained] for column in range(3))

        protocol = ChannelProtocol(requested_bits, multiplier)
    else:
        protocol = protocol_class(
            requested_bits, multiplier, rng=random.Random(seed),
            basis_z_probability=case.basis_z,
            channel_error_rate=case.flip, loss_rate=case.loss,
            parameter_failure=case.epsilon, verification_failure=case.epsilon,
            privacy_failure=case.epsilon,
        )

    tracemalloc.start()
    start = perf_counter()
    try:
        result = protocol.execute(
            with_eavesdropper=case.intercept > 0,
            eavesdropper_intercept_rate=case.intercept,
        )
        elapsed = perf_counter() - start
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    if legacy:
        disclosed = set(result.checked_indices)
        bob = [
            bit for index, bit in enumerate(result.sifted_bob_bits)
            if index not in disclosed
        ][:requested_bits]
        accepted = result.is_secure
        z_error = None
        leakage = None
    else:
        bob = result.bob_final_key
        accepted = result.accepted
        z_pairs = [
            (result.alice_bits[index], result.bob_bits[index])
            for index in result.matching_indices if result.alice_bases[index] == "Z"
        ]
        z_error = mean(a != b for a, b in z_pairs) if z_pairs else None
        leakage = result.reconciliation_leakage

    released = bool(result.final_key)
    agreed = released and bob == result.final_key
    efficiency = None
    if leakage and z_error and z_error < 1:
        h2 = -z_error * math.log2(z_error) - (1 - z_error) * math.log2(1 - z_error)
        efficiency = leakage / (len(z_pairs) * h2)
    return {
        "accepted": accepted,
        "release_on_rejection": released and not accepted,
        "released": released,
        "agreed": agreed,
        "accepted_agreement": accepted and agreed,
        "sample": result.sample_size,
        "sample_qber": result.error_rate,
        "upper": getattr(result, "phase_error_upper", None),
        "z_bit_error": z_error,
        "extractable": getattr(result, "extractable_bits", None),
        "output_bits": len(result.final_key),
        "agreed_bits_per_pulse": len(result.final_key) / case.pulses if agreed else 0,
        "leakage": leakage,
        "verification_bits": getattr(result, "verification_bits", None),
        "reconciliation_efficiency": efficiency,
        "rejection_reason": getattr(result, "rejection_reason", None),
        "runtime_ms": elapsed * 1000,
        "peak_python_kib": peak / 1024,
    }


def summarize(rows, expected):
    summary = {}
    for metric in rows[0]:
        values = [row[metric] for row in rows if row[metric] is not None]
        if not values:
            summary[metric] = None
        elif metric == "rejection_reason":
            summary[metric] = {value: values.count(value) for value in sorted(set(values))}
        elif metric in ("runtime_ms", "peak_python_kib"):
            summary[metric] = median(values)
        else:
            summary[metric] = mean(values)
    summary["agreement_given_release"] = (
        sum(row["agreed"] for row in rows) / sum(row["released"] for row in rows)
        if any(row["released"] for row in rows) else None
    )
    errors = [abs(row["sample_qber"] - expected) for row in rows if row["sample_qber"] is not None]
    summary["qber_mae"] = mean(errors) if errors else None
    summary["high_qber_acceptance"] = summary["accepted"] if expected > 0.11 else None
    summary["low_qber_rejection"] = 1 - summary["accepted"] if expected <= 0.11 else None
    summary["expected_qber"] = expected
    summary["seeds"] = len(rows)
    return summary


def run(args, source):
    sys.path.insert(0, str(source / "backend"))
    from core import BB84Protocol, QiskitBB84Protocol

    protocol = BB84Protocol if args.backend == "python" else QiskitBB84Protocol
    if protocol is None:
        raise SystemExit("The Qiskit backend requires Qiskit and qiskit-aer.")
    aer_rng = seed_aer() if args.legacy and args.backend == "qiskit" else None
    if args.backend == "qiskit":
        defaults = ("small-clean", "original-size-clean", "original-size-intercept")
    else:
        defaults = LEGACY_CASES if args.legacy else CASES
    selected = args.cases or defaults
    for name in selected:
        if args.legacy and name not in LEGACY_CASES:
            raise SystemExit(f"{name} changes a parameter unavailable in the original implementation.")
        case = CASES[name]
        rows = [trial(protocol, case, seed, args.legacy, aer_rng) for seed in range(args.seeds)]
        print(json.dumps({"case": name, **summarize(rows, case.expected_qber)}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backend", choices=["python", "qiskit"], default="python")
    parser.add_argument("--seeds", type=int, default=32)
    parser.add_argument("--cases", nargs="+", choices=list(CASES))
    parser.add_argument("--legacy", action="store_true", help=f"Use original commit {BASELINE}")
    args = parser.parse_args()
    if args.seeds < 1:
        parser.error("--seeds must be positive")
    if args.legacy:
        archive = subprocess.check_output(
            ["git", "archive", "--format=zip", BASELINE, "backend"], cwd=ROOT,
        )
        with TemporaryDirectory() as workspace, ZipFile(io.BytesIO(archive)) as snapshot:
            snapshot.extractall(workspace)
            run(args, Path(workspace))
    else:
        run(args, ROOT)


if __name__ == "__main__":
    main()
