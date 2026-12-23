# frontend/src/components/

## Purpose
Panels on the page. Apart from `Controls.jsx` and `ProtocolInfo.jsx`, each takes the `result` of a
run.

## Contents
- `Controls.jsx`: settings form and run button.
- `ErrorRate.jsx`: measured error rate against the limit.
- `Statistics.jsx`: counts for the run.
- `Dashboard.jsx`: the key budget: usable bits, leakage and verification.
- `SecretKey.jsx`: the accepted key, or that there is none.
- `ProtocolInfo.jsx`: short explanation of BB84.

## How it fits in
Rendered by `frontend/src/App.jsx`.

## Gotchas
- `result.key` and the error rate can be null.
