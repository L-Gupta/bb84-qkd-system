# backend/api/

## Purpose
The HTTP layer.

## Contents
- `__init__.py`: public names.
- `routes.py`: all endpoints under `/api`: single run, batch, protocol info, threshold,
  interception analysis, health.
- `models.py`: Pydantic models with the allowed ranges, including limits on total pulses.

## How it fits in
Uses Qiskit when it is installed, otherwise the Python version. Documented in `docs/API.md`.

## Gotchas
- A rejected run is a normal 200 response with `success: false`, not an error.
- Some fields are kept only for older clients. Their descriptions say so.
