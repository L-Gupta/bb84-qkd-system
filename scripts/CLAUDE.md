# scripts/

## Purpose
Developer scripts, run from the project root.

## Contents
- `verify.sh`: Runs the backend tests, then lints and builds the frontend. Stops at the first
  failure.

## How it fits in
CI (`.github/workflows/ci.yml`) runs `verify.sh`, so a local pass and a CI pass mean the same
thing.

## Gotchas
- It needs the root `requirements.txt`. Without Qiskit, two test files fail to load.
