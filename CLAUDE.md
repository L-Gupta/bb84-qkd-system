# BB84 QKD System

A simulator of the BB84 quantum key distribution protocol, with an eavesdropper, realistic key checks and a web dashboard.

For learning and experimenting. A user chooses the channel conditions and the eavesdropper, runs the protocol, and sees whether a shared
key was accepted and why. It is a simulation only: one process sees both sides' secrets, so nothing here is a secure channel.

## Commands

```bash
# Backend (http://localhost:8000, API docs at /docs). Run from the repo root
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt                       # full set, with Qiskit and pytest
PYTHONPATH=backend python -m uvicorn main:app --reload

# Frontend (http://localhost:5173)
cd frontend && npm ci && npm run dev

# Backend tests only
PYTHONPATH=backend python -m pytest backend/tests

# From the project root: every check. This is the definition of "done".
bash scripts/verify.sh
```

## Layout

Every folder has its own `CLAUDE.md`, and each one builds on those below it. This file is the top.
Start here and go deeper only when you need detail. Rules: `.claude/rules/context-sync.md`.

| Path | What it is |
|---|---|
| `backend/` | FastAPI API and the simulator |
| `frontend/` | React dashboard, built with Vite |
| `experiments/` | Scripts behind the published results |
| `docs/` | Protocol theory, results, API, frontend and deployment |
| `render.yaml` | Backend deployment on Render |
| `requirements.txt` | Full development set. `backend/requirements.txt` is the small production set, without Qiskit |
| `raw.py` | The original prototype, kept for history. It is React code despite the `.py` ending |
| `docs/specs/` | One spec per feature, from `_TEMPLATE.md` |
| `scripts/verify.sh` | Runs the backend tests, then lints and builds the frontend. CI runs the same script |
| `TODO.md` | The whole plan for agents: goal, scope, every feature in build order |
| `PROGRESS.md` | Where we are now, for the user: current task, next task, completed |
| `DECISIONS.md` | Why things are the way they are. Check before proposing a design change |
| `THREATS.md` | Open threats by level, fixed ones at the bottom |
| `.claude/rules/` | Working rules, loaded automatically |

## Keep the project files current

After every finished sub-task, feature or other change to the codebase, update these before moving
on, without being asked. Commit them together with the change.

| File | What to do |
|---|---|
| `PROGRESS.md` | Tick the sub-task and update the status bar. Move a task to Completed only when every sub-task is ticked, then set Next from `TODO.md` |
| `TODO.md` | Change a feature's status when it starts, pauses or finishes. Add features the user agreed to |
| `DECISIONS.md` | Add an entry for each important technical choice: what we chose and why |
| `THREATS.md` | Log new threats, close fixed ones |
| Nested `CLAUDE.md` files | Update the changed folder's file, then its parents if their summary changed |

Read `PROGRESS.md` first in every session, then `TODO.md` to pick or plan work. If a file needs no change, leave it alone. Write only
what happened. If you're unsure a decision was final, mark it `Proposed`.

## Git workflow

- Never commit directly to `main`. Start each piece of work on a branch: `feat/<short-desc>`,
  `fix/<short-desc>`, `exp/<short-desc>` or `chore/<short-desc>`. HIGH threats get their own branch.
- One logical change per commit, made as each unit of work is finished.
- Conventional messages: `feat:`, `fix:`, `refactor:`, `test:`, `exp:`, `docs:`, `chore:`. Subject
  under 72 characters, no period at the end.
- Merge through a pull request. Merging is the user's call.
- Never force-push or hard-reset without explicit confirmation.

## Building a feature

1. Agree on the design first. Write a spec in `docs/specs/` for anything bigger than a small change.
   Mark it `in-progress` in `TODO.md` and make it the current task in `PROGRESS.md`, split into
   sub-tasks.
2. Write tests for the acceptance criteria, then implement.
3. Run `bash scripts/verify.sh` before committing. Fix the code, not the check: never skip, delete
   or loosen a test to get a pass.
4. Fix every open HIGH and MEDIUM threat, then push and open the PR.
5. Report what actually ran. Never claim a pass you didn't see.

## Threats

- Secrets live only in `.env`, which is gitignored. List every variable in `.env.example` with a
  dummy value.
- Log anything that harms production or could in `THREATS.md` as you notice it, and tell the user.
- HIGH: stop and fix it now on its own branch. MEDIUM: fix it on the feature branch before the PR.
  LOW: fix it when convenient. Name the IDs fixed in the PR description. Full steps:
  `.claude/rules/threats.md`.

## Project-specific rules

- Fail closed. A run that misses any check returns no key. Never add a path that shows a key from a rejected run.
- Don't claim security. Results are "accepted by the simulator". `is_secure` and `eavesdropper_detected` are old
  names kept for compatibility.
- Error rate alone can't tell an eavesdropper from noise. Don't present it as detection.
- Qiskit is optional, and production runs without it. Code must work when `QISKIT_AVAILABLE` is false.
- Numbers in `README.md` and `docs/EXPERIMENTS.md` come from the scripts. If the protocol changes, run them again.
