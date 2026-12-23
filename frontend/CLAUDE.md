# frontend/

## Purpose
React dashboard, built with Vite and deployed to Vercel.

## Contents
- `src/`: application source.
- `public/`: icons and the link preview image.
- `index.html`: page shell and metadata.
- `package.json`: scripts `dev`, `build`, `lint`, `preview`.
- `vite.config.js`: dev server, forwards `/api` to the local backend.
- `eslint.config.js`: lint rules.
- `vercel.json`: forwards `/api` to the Render backend in production.
- `.gitignore`: frontend-only ignores.

## How it fits in
Set `VITE_API_URL` only to use a different backend address.
