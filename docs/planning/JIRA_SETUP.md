# Jira Setup Guide

How the project backlog is tracked in Jira Cloud (free plan).

- Site: <https://tanvircoucse.atlassian.net/browse/KAN>
- Project: `Online Course Platform`, key **`KAN`** (team-managed, Kanban)
- Imported on 2026-11-17: **110 work items** (15 Epics, 71 Stories, 24 Tasks)

## 1. Files in this folder

| File | Purpose |
|------|---------|
| `jira_backlog.csv` | Source of truth for the backlog: every Epic/Story/Task with acceptance criteria |
| `jira_issue_map.json` | Maps each CSV `Issue ID` to the Jira key it was created as (e.g. `"702": "KAN-60"`) |
| `../../scripts/jira_import.py` | Creates the backlog in Jira through the REST API |
| `../../.env.jira.example` | Template for the credentials file `.env.jira` (never commit `.env.jira`) |

## 2. Re-running the import (only needed if the backlog changes)

1. Copy `.env.jira.example` to `.env.jira` and fill in your site URL, email, API token
   (<https://id.atlassian.com/manage-profile/security/api-tokens>) and project key `KAN`.
2. Preview: `python scripts/jira_import.py --dry-run`
3. Create: `python scripts/jira_import.py`

Items already listed in `jira_issue_map.json` are skipped, so re-running never creates duplicates.
To add a new item: append a row to the CSV with a new unique `Issue ID`, then run the script.

### Alternative: manual CSV import (no script)
Board **⋯ menu → Import work items** (or ⚙ **Settings → System → External System Import → CSV**),
upload the CSV, then map: Issue ID → Issue ID, Parent ID → Parent, Issue Type, Summary,
Description, Priority, Labels (×2) → Labels.

## 3. How the backlog is organized

| Concept  | Meaning |
|----------|---------|
| **Epic** | A module (Auth, Courses, Enrollment, ...). `E01`–`E15` = `KAN-1`–`KAN-15`. |
| **Story** | A user-facing feature: *"As a ... I want ... so that ..."* + acceptance criteria. |
| **Task** | Technical work with no direct user-facing behavior (setup, tooling). |
| **Label `phase-N`** | Build order. Finish phase 0 before phase 1, and so on. |
| **Label `public/student/instructor/admin/system/auth`** | Which role/area it belongs to. |
| **Priority** | Highest = core MVP, Low = nice-to-have. |

## 4. Build order (Kanban: filter the board by phase label)

| Order | Label | Goal |
|-------|-------|------|
| 1 | phase-0 | Project runs, DB connected, tests pass (KAN-16 to KAN-27) |
| 2 | phase-1 | Users can register / log in |
| 3 | phase-2 | Instructors build courses |
| 4 | phase-3 + phase-4 | Students browse, enroll, learn, review |
| 5 | phase-5 | Admin workflows |
| 6 | phase-6 | Videos and materials |
| 7 | phase-7 + phase-8 | Blog, dashboards, polish |
| — | backlog | Paid courses and extras (later) |

## 5. Workflow habit (industry practice)

- Move an item to **In Progress** before you start it, and to **Done** only when every acceptance criterion passes.
- Name git branches after the issue key: `feature/KAN-29-register-endpoint`.
- Start commit messages with the key: `KAN-29 Add register endpoint`.
  Jira then links commits to issues once GitHub is connected.
