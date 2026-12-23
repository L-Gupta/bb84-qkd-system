# frontend/src/services/

## Purpose
Backend access.

## Contents
- `api.js`: Axios client with one method per endpoint and a 30 second timeout.

## How it fits in
Uses `VITE_API_URL`, or `/api` when it isn't set.
