# Architecture

## Overview

Online Course Platform is a REST API built with **FastAPI** and **PostgreSQL**.
The code is organised into **feature modules** (one folder per feature, such as `users` or `courses`),
and each module is split into the same **layers**: router -> service -> repository -> model.

## Folder structure

```text
app/
  __init__.py          # makes "app" a Python package
  core/                # shared infrastructure used by every feature
    __init__.py        #   later: config (settings), security (passwords, JWT), database (connection)
  modules/             # one sub-folder per feature
    __init__.py
    users/             # example feature module
      __init__.py
      router.py        # HTTP endpoints (receives requests, returns responses)
      schemas.py       # Pydantic models: shape of the data coming in and going out
      service.py       # business rules
      repository.py    # database queries
      models.py        # SQLAlchemy models: the database tables
docs/                  # project documentation (this file, Jira planning)
```

Every folder that holds Python code has an `__init__.py`, so it is a package
and can be imported with a dotted path, e.g. `from app.modules.users.service import ...`.

## The layers

A request travels down the layers, and the response travels back up.

| Layer | File | Job | Restaurant analogy |
|---|---|---|---|
| Router | `router.py` | Receives the HTTP request, validates it with a schema, calls the service, returns the response. No business rules. | Waiter |
| Schemas | `schemas.py` | Defines and validates the data the API accepts and returns. | Order form |
| Service | `service.py` | Business rules, e.g. "an email can only be registered once". Decides *what* happens. | Chef |
| Repository | `repository.py` | The only code that reads from and writes to the database. Decides *how* data is stored and found. | Storekeeper |
| Model | `models.py` | A database table described as a Python class. | Shelves |

```text
HTTP request -> router -> service -> repository -> model / database
```

## Rules

1. **Each layer only calls the layer directly below it.** A router never talks to a repository.
2. **Only the repository talks to the database.** Services and routers never run queries.
3. **Routers stay thin.** They translate HTTP to Python and back; the logic lives in the service.
4. **Schemas are the API's public shape; models are the database's shape.** Never return a model directly.
5. **Shared code goes in `app/core/`**, feature code stays inside its own module.
6. **Modules use another module only through its service**, never through its repository or models directly.

## Adding a new feature

Example: a `courses` feature.

1. Create the folder `app/modules/courses/`.
2. Add an empty `__init__.py` to make it a package.
3. Add the five layer files: `router.py`, `schemas.py`, `service.py`, `repository.py`, `models.py`.
4. Build it bottom-up: model -> repository -> service -> schemas -> router.
5. Register the module's router in the API v1 router (set up in KAN-23), so its endpoints appear under `/api/v1`.
6. Create an Alembic migration for any new tables (see KAN-22), and add tests for the service and endpoints.
