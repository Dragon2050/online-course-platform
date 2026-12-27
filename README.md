# Online Course Platform

A mini Udemy-style learning platform built as a **REST API** with **FastAPI** and **PostgreSQL**.
Instructors create and publish video courses, students enroll and track their progress, and admins keep the platform healthy.

> This is a learning project, built step by step with industry best practices: layered architecture, migrations, tests, and role-based access control.

## Tech Stack

- **FastAPI**: web framework for the REST API
- **PostgreSQL**: relational database
- **SQLAlchemy 2.0 (async)**: ORM for talking to the database
- **Alembic**: database migrations
- **Pydantic**: data validation and settings
- **JWT**: authentication (access + refresh tokens)
- **Docker Compose**: runs PostgreSQL locally
- **Pytest**: automated testing
- **uv**: Python package and environment manager

## Features

### Student
- Browse, search and filter published courses
- Enroll in courses (free)
- Watch video lessons and download lesson materials
- Mark lessons complete and track course progress
- Leave one review per course
- Apply to become an instructor

### Instructor
- Create courses with sections and lessons
- Upload lesson videos and attach materials (PDFs, slides, code)
- Publish or unpublish their own courses
- See enrolled students, their progress, and reviews
- Write blog posts on any topic

### Admin
- Approve or reject instructor applications
- Suspend or unsuspend users
- Remove inappropriate reviews and moderate content
- View platform statistics

## Authorization Model

Every protected action passes through one or more of these checks:

| Check | Question it answers | Example |
|---|---|---|
| **Role** | Is this user an instructor? | Only instructors can create courses |
| **Ownership** | Is this *their* course? | Instructors edit only their own courses |
| **Enrollment** | Is this student enrolled? | Only enrolled students can watch lessons |

## Project Planning

Work is tracked in Jira (project key `KAN`). The full backlog lives in
[`docs/planning/jira_backlog.csv`](docs/planning/jira_backlog.csv). See
[`docs/planning/JIRA_SETUP.md`](docs/planning/JIRA_SETUP.md) for details.

## Getting Started

### Database (PostgreSQL in Docker)

1. Create your local settings file: `cp .env.example .env`, then set your own `POSTGRES_PASSWORD`.
2. Start PostgreSQL: `docker compose up -d`
3. Check it is running: `docker compose ps`

This creates two databases: `ocp_dev` for development and `ocp_test` for automated tests.
Data is kept in the `pgdata` volume, so it survives restarts.

- Stop: `docker compose down` (data is kept)
- Reset everything: `docker compose down -v` (**deletes all data**)
