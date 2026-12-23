# backend/utils/

## Purpose
Helpers for presenting results.

## Contents
- `__init__.py`: package description.
- `key_utils.py`: converts keys between bits, hex, bytes and base64, and measures key quality.
- `statistics.py`: efficiency, error and key rates, the summary for one run, and comparisons
  between runs.

## How it fits in
Used by `backend/api/routes.py`.

## Gotchas
- These numbers are for display. Whether a key is accepted is decided in
  `backend/core/finite_key.py`.
