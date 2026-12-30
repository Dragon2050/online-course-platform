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
  KAN-19 (PostgreSQL with Docker Compose), merged via PR #3 and PR #4 (security fix), branches deleted, Jira Done.
  `docker-compose.yml`: service `db`, `postgres:18`, container `ocp-postgres`, `restart: unless-stopped`, port
  `"127.0.0.1:5432:5432"` (localhost only), credentials from `.env` as `${POSTGRES_USER:?set it in .env}` etc.;
  named volume `pgdata` at `/var/lib/postgresql` (PostgreSQL 18 path); init script
  `docker/postgres/init/01-create-test-db.sql` (`CREATE DATABASE ocp_test;`, runs only on an EMPTY volume);
  README "Getting Started > Database". pgAdmin skipped (only a viewer; rule 5). `ocp_dev_password` is in the
  public Git history: never use it; each laptop uses its own random password (`openssl rand -hex 16`).
  Inside the container PostgreSQL trusts local connections, so test passwords from the host.
  The user has also learned: Docker image / container / volume / Compose, YAML indentation, `.env` vs
  `.env.example`, named volume vs bind mount, `down` vs `down -v`, localhost vs 0.0.0.0, what pgAdmin is.
  KAN-20 (configuration with pydantic-settings), merged via PR #5, branch deleted, Jira Done.
  `app/core/config.py`: `Settings(BaseSettings)` with `model_config = SettingsConfigDict(env_file=".env",
  extra="ignore")`, `app_name`, `database_url` (`postgresql+asyncpg://ocp:<password>@localhost:5432/ocp_dev`),
  `jwt_secret_key: SecretStr`, `jwt_algorithm = "HS256"`, `access_token_expire_minutes = 15`,
  `refresh_token_expire_days = 7`, `upload_dir: Path = Path("media")`, `max_video_size_mb = 500`,
  `max_material_size_mb = 20`; `@lru_cache def get_settings() -> Settings`. `.env.example` has
  `DATABASE_URL`, `JWT_SECRET_KEY=change-me` and an `# Uploads` group.
  The user has also learned: pydantic-settings, database URL format, JWT / access vs refresh tokens,
  `SecretStr`, `ruff format` / `ruff check --fix`, import groups (I001), `pathlib.Path`, functions, type hints,
  decorators, `@lru_cache`, `git fetch --prune`.
- **In progress:** KAN-21 (async SQLAlchemy engine, session and Base model; Jira: In Progress) on branch
  `feature/KAN-21-database`. Card criteria: async engine + `async_sessionmaker`; `get_db_session` dependency
  yields a session per request; declarative Base with naming conventions; reusable mixins (id, created_at,
  updated_at). **Decision: UUID primary keys** (not guessable, don't leak counts).
  - Done (2026-12-30): `app/core/database.py` with `engine = create_async_engine(get_settings().database_url)`,
    `SessionLocal = async_sessionmaker(engine, expire_on_commit=False)`, `async def get_db_session()` with
    `async with SessionLocal() as session: yield session` (tested: `select 1` works). Commented with the
    library analogy (building = engine, front desk = sessionmaker, door guard = get_db_session).
    `app/core/base.py` with `NAMING_CONVENTION` (pk/fk/uq/ix/ck) and `class Base(DeclarativeBase)` using
    `MetaData(naming_convention=...)`. Ruff passes.
  - **Next: step 5** (explained, not done yet): add `UUIDMixin` (`id: Mapped[uuid.UUID] = mapped_column(
    primary_key=True, default=uuid.uuid4)`) and `TimestampMixin` (`created_at` / `updated_at`,
    `DateTime(timezone=True)`, `server_default=func.now()`, `updated_at` also `onupdate=func.now()`) to
    `app/core/base.py`, with comments (the "rubber stamps" analogy). Then commit, PR, merge, Jira Done.
- **Home laptop (one-time, if not done yet):** create `.env` from `.env.example` with its OWN values: a new random
  `POSTGRES_PASSWORD` (never `ocp_dev_password`), the same password inside `DATABASE_URL`, and a new
  `JWT_SECRET_KEY` (`openssl rand -hex 32`; in PowerShell use
  `uv run python -c "import secrets; print(secrets.token_hex(32))"`). Then `docker compose up -d` and check
  `docker compose exec db psql -U ocp -d ocp_dev -c "\l"` shows `ocp_dev` and `ocp_test`.
  Each laptop has its own database and secrets; the home PC never connects to the office database.
- **Next session:** `git fetch` -> `git switch feature/KAN-21-database` -> `git pull`; on the home laptop do the
  one-time setup above first, then continue KAN-21 at step 5. Session ended 2026-12-30.
- **Claude Code in VS Code:** the office laptop now uses the Claude Code extension (signed in with the Claude.ai
  subscription). Conversations are stored per PC and per folder; `claude --continue` resumes the latest one.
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
