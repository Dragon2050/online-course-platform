# CLAUDE.md

Context for Claude Code. Read this at the start of every session, on any laptop.

## About the developer
- Beginner learning **FastAPI, REST API design, PostgreSQL** and professional project structure through this project.
- Works on **two laptops** with the same Claude account. GitHub is the single source of truth.

## How to work with me (IMPORTANT)
- **One small step per message.** Then stop and wait for "done". Don't list long plans or preview the steps after it.
- **I write the code myself** in VS Code. Explain the what, why and how in simple language, and show short snippets only when a concept needs one.
- After I say "done": **check my work** (read files, run read-only checks such as git status, tests or versions) and give feedback. Don't edit my code unless I ask.
- Create or overwrite files only when I explicitly ask.
- Think and structure like a **software architect**: industry best practices, layered design.
- Link every step to its Jira card (`KAN-xx`).

## Project
Mini Udemy: Online Course Platform REST API. Roles: **Student, Instructor, Admin**.
See `README.md` for features and `docs/planning/` for the full backlog.

### Decisions already made (don't re-open them)
- **Free courses only** for now. Price + mock checkout come later (Epic KAN-15).
- **One role per user**: student -> instructor after admin approval. Instructors can enroll in OTHER instructors' courses, not their own.
- **Local disk storage** for videos and materials, behind a storage interface (S3 possible later).
- Three authorization checks: **role**, **ownership**, **enrollment**.

### Tech stack
Python 3.13 (managed by **uv**), FastAPI, PostgreSQL (Docker Compose), SQLAlchemy 2.0 async + asyncpg,
Alembic, Pydantic v2 / pydantic-settings, JWT (PyJWT), pwdlib[argon2], pytest + httpx, ruff.
Layered architecture: **router -> service -> repository -> model**.

### Project tracking
- Jira Cloud: <https://tanvircoucse.atlassian.net/browse/KAN>, key **KAN**, Kanban board.
- Backlog source: `docs/planning/jira_backlog.csv`; CSV-id -> Jira-key map: `docs/planning/jira_issue_map.json`.
- Build order = `phase-N` labels. Phase 0 = KAN-16 to KAN-27.
- Branches: `feature/KAN-xx-short-name`. Commits start with the key: `KAN-xx Do something`.

## Two-laptop rules
1. **Start of session:** `git pull`. **End of session:** commit + `git push` (even unfinished work, on a feature branch).
2. **Secrets are never in Git.** `.env` and `.env.jira` are created by hand on each laptop from the committed
   `.env.example` / `.env.jira.example`. Real secrets (API tokens) are kept in a password manager.
3. **New setting = update `.env.example` in the same commit.**
4. **Each laptop has its own local database** (Postgres in Docker). Never sync DB files. Rebuild with:
   `docker compose up -d` -> `alembic upgrade head` -> seed script (optional).
5. **Never change tables by hand** (pgAdmin or raw SQL). Every schema change is a committed Alembic migration.
6. Uploaded media (`media/`) is local per laptop and git-ignored.

### Setting up a new laptop
1. Install Git, uv, Docker Desktop (WSL 2), VS Code (+ extensions; turn on VS Code Settings Sync).
2. `git config --global` user.name / user.email / `init.defaultBranch main` / `core.autocrlf true`.
3. `git clone https://github.com/Dragon2050/online-course-platform.git`
4. Copy `.env.example` -> `.env` (and `.env.jira.example` -> `.env.jira` if needed). Fill in the values.
5. Once those steps exist: `uv sync`, `docker compose up -d`, `uv run alembic upgrade head`.

## Current progress
> Update this section at the end of every session, before pushing.

- **Done:** KAN-16 (Git repo, `.gitignore`, `README.md`, `CLAUDE.md`). KAN-17 (Python 3.13 pinned, `pyproject.toml`
  with 7 runtime deps + dev group pytest/pytest-asyncio/ruff, `uv.lock`), merged via PR #1, branch deleted.
  The user has learned: branches, commits, pull requests, merging, deleting merged branches.
- **In progress:** KAN-18 (Jira: In Progress) on branch `feature/KAN-18-project-structure`, all work pushed.
  Decision: **feature-based modules** (Jira card description updated to match). Built: `app/`, `app/core/`,
  `app/modules/`, `app/modules/users/` with empty `router.py`, `schemas.py`, `service.py`, `repository.py`,
  `models.py` (every package has an empty `__init__.py`), plus `docs/architecture.md` (written by Claude at the
  user's request; the user may reword it). The user has learned: modules vs packages and why `__init__.py` exists.
  Mounting routers under `/api/v1` belongs to KAN-23, not KAN-18.
- **Next session:** `git pull` on the KAN-18 branch, then finish KAN-18: open a pull request -> merge ->
  delete the branch -> `git switch main` + `git pull` -> move KAN-18 to Done. Then KAN-19 (PostgreSQL with
  Docker Compose). Session ended 2026-12-22.
- **Laptops:** both fully set up and in sync.
  - **Home laptop (Windows):** uv, Docker Desktop, VS Code + `.venv` interpreter, `.env.jira`.
  - **Office laptop (Ubuntu 26.04):** Git, GitHub CLI (`gh`, logged in as Dragon2050, used by Git for HTTPS),
    uv, Python 3.13 via `uv sync`, VS Code (snap) + extensions, `.env.jira` (own API token, tested),
    Docker Engine + Compose v2 from Ubuntu packages (user is in the `docker` group, no sudo needed).
- **Pending idea:** write the README "Getting Started" section (human setup checklist); user hasn't decided yet.
- **VS Code `.vscode/settings.json`** is git-ignored, so each laptop has its own:
  `"python-envs.defaultEnvManager": "ms-python.python:venv"` plus `"python.defaultInterpreterPath"` set to
  `"${workspaceFolder}\\.venv\\Scripts\\python.exe"` on Windows or `"${workspaceFolder}/.venv/bin/python"` on Linux.
  Windows only, if the terminal won't activate: `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`.
- **Notes:** System Python is 3.15 on the home laptop and 3.14 on the office laptop, so always use the uv-managed
  Python 3.13 for this project.
