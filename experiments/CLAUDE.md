# experiments/

## Purpose
Scripts that produce the published numbers. They print JSON Lines.

## Contents
- `compare_protocols.py`: runs the current simulator, or the original with `--legacy`, over seeded
  channels.
- `benchmark_primitives.py`: `coverage` checks the error bound exactly, `hashing` times the key
  hashing.

## How it fits in
They import from `backend/core/`. Results are written up in `docs/EXPERIMENTS.md`.

## Gotchas
- `--legacy` unpacks an old commit from git history, so it fails in a shallow clone.
