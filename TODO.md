# TODO: BB84 QKD System

The whole plan: scope, long-term goal, and every feature in build order. Written for the Claude
agents building the project. `PROGRESS.md` is the user's short view of where we are now.

> Drafted on 2026-12-23 from the README and the code. Features marked `paused` are suggestions the user
> has not agreed to. Change one to `todo` to approve it.

## Goal

Someone learning about quantum key distribution can see how BB84 behaves under noise, loss and eavesdropping, including when
it must refuse to make a key. Done means the simulator's claims are honest, tested and reproducible.

## Scope

**In scope:** ideal-qubit simulation in Python and Qiskit, intercept-resend attacks, finite-size key checks, a dashboard, and reproducible experiments.

**Out of scope:** real key exchange, real quantum hardware, and an authenticated classical channel (see "Limits" in `README.md`).

## How agents use this file

1. Pick the first feature, top to bottom, that is `todo` and whose dependencies are all `done`.
   If one is already `in-progress`, continue that one instead.
2. Set it to `in-progress` and make it the current task in `PROGRESS.md`, with its sub-tasks.
3. When every sub-task is ticked, set it to `done`, then update Completed and Next in `PROGRESS.md`.
4. If nothing can be picked, stop and tell the user why.

| Status | Meaning |
|---|---|
| `todo` | Ready once its dependencies are done |
| `in-progress` | Being built |
| `paused` | Waiting on the user. Say what for |
| `human-only` | Agents must not touch it. Say why |
| `done` | Every sub-task finished |

Agents may change statuses and add features the user agreed to. Changing the goal, the scope or the
order is the user's call: suggest it, don't do it.

## Roadmap

Milestones in order, each one a usable step toward the goal. Features inside are in build order.

```
### Milestone 1: <what works at the end of it>
- **<Feature>** · slug: `<slug>` · status: todo · depends on: none
  - <what it does and why it's needed>
```

### Milestone 1: Working simulator
- **BB84 simulation, API and dashboard** · slug: `simulator` · status: done · depends on: none
- **Render and Vercel deployment** · slug: `deployment` · status: done · depends on: `simulator`

### Milestone 2: Honest results
- **Finite-size key checks** · slug: `finite-key` · status: done · depends on: `simulator`
- **Comparison with the original version** · slug: `experiments` · status: done · depends on: `finite-key`

### Milestone 3: Show more of it
- **Key budget planner in the API and dashboard** · slug: `budget-planner` · status: paused · depends on: `finite-key`
  - `backend/core/key_budget.py` can suggest how many transmissions a key needs, but no endpoint uses it.
- **Batch and eavesdropper charts** · slug: `analysis-charts` · status: paused · depends on: none
  - The API has batch runs and an interception analysis. The dashboard only shows single runs.

## Later

Ideas that aren't part of the plan yet. Agents don't pick from here.
