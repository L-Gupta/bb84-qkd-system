"""Evaluate finite-population coverage and packed Toeplitz hashing."""

import argparse
import json
from math import comb
from pathlib import Path
import random
from statistics import median
import sys
from time import perf_counter
import tracemalloc

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from core.finite_key import phase_error_upper, toeplitz_hash


def missed_mass(total, errors, tested, failure):
    """Enumerate hypergeometric outcomes under one fixed error population."""
    remaining = total - tested
    missed = 0
    for observed in range(max(0, tested - (total - errors)), min(tested, errors) + 1):
        upper = phase_error_upper(observed, tested, remaining, failure)
        if (errors - observed) / remaining > upper:
            missed += comb(errors, observed) * comb(total - errors, tested - observed)
    return missed / comb(total, tested)


def coverage():
    for total, tested in ((20, 1), (64, 10), (128, 32), (512, 256), (512, 480)):
        for failure in (1e-3, 1e-6):
            worst = max(missed_mass(total, errors, tested, failure) for errors in range(total + 1))
            print(json.dumps({
                "population": total,
                "sample": tested,
                "epsilon": failure,
                "worst_missed_mass": worst,
                "minimum_coverage": 1 - worst,
            }))
            assert worst <= failure


def reference_hash(bits, seed, output_length):
    """Direct GF(2) matrix-vector multiplication using seed indices."""
    return [
        sum(bit * seed[output_length - 1 - row + col] for col, bit in enumerate(bits)) % 2
        for row in range(output_length)
    ]


def measure(hash_function, dimensions):
    input_length, output_length = dimensions
    timings, outputs = [], []
    peak = 0
    for seed in range(8):
        rng = random.Random(seed)
        bits = [rng.getrandbits(1) for _ in range(input_length)]
        diagonals = [rng.getrandbits(1) for _ in range(input_length + output_length - 1)]

        start = perf_counter()
        output = hash_function(bits, diagonals, output_length)
        timings.append((perf_counter() - start) * 1000)
        outputs.append(output)

        if seed == 0:
            tracemalloc.start()
            try:
                hash_function(bits, diagonals, output_length)
                _, peak = tracemalloc.get_traced_memory()
            finally:
                tracemalloc.stop()
    return outputs, median(timings), peak / 1024


def hashing():
    for input_length, output_length in ((64, 32), (1024, 256), (8192, 1024)):
        dimensions = (input_length, output_length)
        ref, ref_ms, ref_kib = measure(reference_hash, dimensions)
        packed, packed_ms, packed_kib = measure(toeplitz_hash, dimensions)
        assert ref == packed
        print(json.dumps({
            "columns": input_length,
            "rows": output_length,
            "reference_ms": ref_ms,
            "packed_ms": packed_ms,
            "speedup": ref_ms / packed_ms,
            "reference_peak_kib": ref_kib,
            "packed_peak_kib": packed_kib,
        }))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=["coverage", "hashing"])
    args = parser.parse_args()
    {"coverage": coverage, "hashing": hashing}[args.study]()
