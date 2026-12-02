# TaskFlow — Modular To-Do List Application

> **CSE 3206 – Software Engineering Sessional (22 Series)**  
> Department of Computer Science & Engineering, Rajshahi University of Engineering & Technology (RUET)

TaskFlow is a persistent, extensible To-Do List web application and REST API built following the full Software Development Lifecycle (SDLC).

---

## Functional Modules (5 Core Modules + Web/API Layer)

1. **Task Management (`app/modules/tasks`)** — CRUD operations, lifecycle transitions (`pending` / `completed`), `standard`, `urgent`, and `recurring` tasks with automatic next-occurrence scheduling.
2. **Category & Project Organization (`app/modules/categories`)** — Color-coded categories with uniqueness validation and SQLite foreign-key relationships.
3. **Smart Filtering & Sorting (`app/modules/filtering`)** — Composable filtering by status, priority, category, keyword search, and overdue status, plus priority/due-date sorting.
4. **Notifications & Reminders (`app/modules/notifications`)** — Event-driven in-app notification feed, overdue task scanner, and extensible webhook observer.
5. **Analytics & Decorated Exports (`app/modules/analytics`)** — Live productivity summary (totals, completion rate, overdue count, priority/category breakdowns) and layered JSON/CSV exports.
6. **REST API, Swagger/OpenAPI & Web UI (`app/api`, `app/static`)** — Typed FastAPI endpoints, interactive `/docs` Swagger UI, and a responsive browser interface.

---

## Design Patterns Applied

| Pattern | Category | Purpose in TaskFlow |
|---|---|---|
| **Factory Method** | Creational | `TaskFactory` subclasses (`StandardTaskFactory`, `UrgentTaskFactory`, `RecurringTaskFactory`) encapsulate task-type defaults and validation. |
| **Decorator** | Structural | `TimestampedExportDecorator` and `SummaryHeaderExportDecorator` dynamically wrap `JSONTaskExporter` and `CSVTaskExporter`. |
| **Strategy** | Behavioral | Interchangeable `TaskFilterStrategy` (`CompositeFilterStrategy`, `OverdueFilterStrategy`, etc.) and `TaskSortStrategy` classes. |
| **Observer** | Behavioral | `TaskEventBus` dispatches `TaskEvent` notifications to `InAppNotificationObserver` and `WebhookNotificationObserver`. |

See [`docs/uml/class_diagram.md`](docs/uml/class_diagram.md) for the full UML class diagram.

---

## Self-Directed Learning Tool: Swagger / OpenAPI 3.1

- Interactive API documentation available at `/docs` (Swagger UI) and `/redoc` (ReDoc).
- Committed API contract at [`docs/openapi.json`](docs/openapi.json), generated via `scripts/export_openapi.py` and verified automatically in CI by `tests/test_openapi_contract.py`.

---

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Run the application
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000` for the Web UI or `http://127.0.0.1:8000/docs` for Swagger UI.

---

## Running Tests & Coverage

```bash
# Unit, repository, API integration, and OpenAPI contract tests with coverage
pytest tests/ --ignore=tests/e2e --cov=app --cov-report=term-missing

# Headless Chrome Selenium E2E browser test
pytest tests/e2e -v
```

Latest verified results: **20/20** unit/integration/contract tests passing (**87%** statement coverage) and **1/1** Selenium E2E test passing.

---

## Git Workflow & Documentation

- **Pull Requests:** `#5` (accepted), `#6` (rejected naive filtering), `#7` (revised Strategy filtering, accepted), `#8` (Observer notifications, accepted), `#9` (Analytics/Decorator/UI, accepted), `#10` (Recurring tasks + merge conflict resolution, accepted), `#11` (Selenium E2E + CI, accepted).
- **Merge Conflict Note:** Concurrent updates on `feat/analytics-and-ui` and `feat/overdue-and-recurring` caused a merge conflict in `app/modules/tasks/service.py` and `README.md`, resolved cleanly in commit `f0df906` while keeping both `get_status_counts()` and `schedule_next_occurrence()`.
- **Full SDLC Report:** [`docs/PROJECT_REPORT.md`](docs/PROJECT_REPORT.md)
- **Learning Log & Reflection Essay:** [`docs/REFLECTION_AND_LEARNING_LOG.md`](docs/REFLECTION_AND_LEARNING_LOG.md)
- **UI Prototype Wireframe:** [`docs/mockups/ui_wireframe.svg`](docs/mockups/ui_wireframe.svg)
