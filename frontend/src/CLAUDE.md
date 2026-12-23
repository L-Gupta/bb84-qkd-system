# frontend/src/

## Purpose
Dashboard source.

## Contents
- `App.jsx`: holds the settings and the result, checks that the backend is up, and runs the
  protocol.
- `main.jsx`: starts React.
- `index.css`: Tailwind import and global styles.
- `App.css`: styles from the Vite template. Nothing imports it.
- `components/`: the panels on the page.
- `services/`: the API client.

## How it fits in
`App.jsx` passes data down. Only `services/api.js` talks to the backend.
