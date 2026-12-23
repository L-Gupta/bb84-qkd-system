# Threats

Anything that harms production or could: security holes, bugs, rough edges. How to handle each
level is in `.claude/rules/threats.md`.

IDs count up (T-01, T-02, ...) and are never reused. Once fixed, an entry shrinks to its ID and
title and moves to the bottom. Never write a secret's value or exploit steps here.

```
### T-01: <short title>
- **Found:** YYYY-MM-DD, on <branch>
- **Location:** <files or service>
- **Problem:** <what's wrong and what it could cause>
- **Fix:** <what needs to change>
```

## High

## Medium

### T-01: Heavy requests aren't limited
- **Found:** 2026-12-23, on chore/project-template (already on main)
- **Location:** `backend/api/routes.py`
- **Problem:** One batch request can simulate up to a million pulses, and nothing limits how often it is called, so a few callers could tie up the free server
- **Fix:** Limit requests per client, and lower the batch cap in production

## Low

### T-02: The licence file is missing
- **Found:** 2026-12-23, on chore/project-template (already on main)
- **Location:** `README.md`
- **Problem:** The README and API say MIT, but there is no `LICENSE` file
- **Fix:** Add one

### T-03: Placeholder contact address in the API docs
- **Found:** 2026-12-23, on chore/project-template (already on main)
- **Location:** `backend/main.py`
- **Problem:** The public API page shows an example email address
- **Fix:** Use a real contact, or remove it

### T-04: The deployment guide has outdated parts
- **Found:** 2026-12-23, on chore/project-template (already on main)
- **Location:** `docs/DEPLOYMENT.md`
- **Problem:** It describes Docker files that don't exist, next to the real Render and Vercel setup
- **Fix:** Keep only what the project uses

## Fixed

One line each: `- T-01: <short title>`
