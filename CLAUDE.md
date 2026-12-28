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
  KAN-18 (layered folder structure), merged via PR #2, branch deleted, Jira Done. Decision: **feature-based
  modules** (Jira card updated to match): `app/core/`, `app/modules/users/` with empty `router.py`, `schemas.py`,
  `service.py`, `repository.py`, `models.py`, every package has an `__init__.py`; `docs/architecture.md` (written
  by Claude at the user's request; the user may reword it). Mounting routers under `/api/v1` belongs to KAN-23.
  The user has also learned: modules vs packages, `__init__.py`, reviewing their own PR (Files changed tab).
- **In progress:** KAN-19 (PostgreSQL with Docker Compose; Jira: still In Progress). Main work merged via PR #3
  (title has a typo, `...Docker Compos`; cosmetic), branch deleted. The user has learned: what Docker is, image /
  container / volume / Compose, YAML indentation (2 spaces per level).
  - **Security fix** on branch `fix/KAN-19-db-local-only`: port is now `"127.0.0.1:5432:5432"` (was open to the
    whole office network), and the office DB password was changed to a random one (`openssl rand -hex 16`),
    because `ocp_dev_password` is in the public Git history of the first KAN-19 commit and must never be used.
    Verified: port closed on the LAN address, new password accepted, old one rejected. Note: inside the container
    PostgreSQL trusts local connections (pg_hba), so test passwords from the host, not with `docker compose exec`.
    **Next:** commit + push this branch, PR `KAN-19 Restrict PostgreSQL to localhost`, merge, delete branch,
    `git switch main` + `git pull`, then move KAN-19 to Done. Then KAN-20.
  - **All acceptance criteria done** (steps 1-12): `docker-compose.yml` (service `db`, `postgres:18`, container
    `ocp-postgres`, `restart: unless-stopped`, port 5432 (now localhost only), credentials read from `.env` as
    `${POSTGRES_USER:?set it in .env}` etc., no secrets in the file); named volume `pgdata` at
    `/var/lib/postgresql` (PostgreSQL 18 path, not `/data`); init script
    `docker/postgres/init/01-create-test-db.sql` (`CREATE DATABASE ocp_test;`) bind-mounted read-only at
    `/docker-entrypoint-initdb.d` (runs only on an EMPTY volume); `.env.example` committed with
    `POSTGRES_USER` / `POSTGRES_PASSWORD` / `POSTGRES_DB`; README "Getting Started > Database" section.
    Office laptop: running, `ocp_dev` + `ocp_test` exist. pgAdmin skipped (optional; psql is enough for now).
  - The user has also learned: `.env` vs `.env.example`, named volume vs bind mount, `down` vs `down -v`.
  - **Home laptop (one-time):** `git switch main` + `git pull`, `cp .env.example .env` and set a NEW random
    password there (never `ocp_dev_password`), then `docker compose up -d` and check with
    `docker compose exec db psql -U ocp -d ocp_dev -c "\l"`. Each laptop has its own database and password;
    the home PC never connects to the office database.
- **Next session:** if the fix branch is not merged yet, `git pull` on `fix/KAN-19-db-local-only` and finish it.
  Session ended 2026-12-28.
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
