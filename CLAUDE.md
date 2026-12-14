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
- **Laptops:** home laptop fully set up (uv, Docker Desktop, VS Code + `.venv` interpreter).
  Office laptop: has Git + uv, code pulled; **NOT yet done there:** `git switch main` -> `git pull` -> `uv sync` ->
  check `uv run python -c "import fastapi, sqlalchemy, pydantic_settings, jwt, pwdlib; print('All good!')"` ->
  VS Code interpreter setup (below). Docker NOT installed there yet (needed from KAN-19).
- **Next session:** if on the office laptop, finish its setup first (one step at a time). Then KAN-18 (layered
  folder structure) on a new branch `feature/KAN-18-project-structure`. The architecture was already explained
  (restaurant analogy: router=waiter, schema=order form, service=chef, repository=storekeeper, model=shelves;
  feature-based modules under `app/modules/`). Session ended 2026-12-14.
- **Pending idea:** write the README "Getting Started" section (human setup checklist); user hasn't decided yet.
- **Other laptop (one-time):** `git switch main` -> `git pull` -> `uv sync` (installs Python 3.13 automatically)
  -> select the `.venv` interpreter in VS Code.
  `.vscode/settings.json` is git-ignored, so set it again there:
  `"python-envs.defaultEnvManager": "ms-python.python:venv"` and
  `"python.defaultInterpreterPath": "${workspaceFolder}\\.venv\\Scripts\\python.exe"`.
  If the terminal won't activate: `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`.
- **Notes:** System Python is 3.15 (too new for some libraries), so use uv-managed Python 3.13 for this project.
