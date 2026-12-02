# CSE 3206 Software Engineering Sessional — Project Report

**Project:** TaskFlow — Modular To-Do List Application  
**Repository:** https://github.com/shoharab512/ToDOlist  
**Author:** Shoharab Ramim (`shoharab512`)  
**Course:** CSE 3206 – Software Engineering Sessional (22 Series), Dept. of CSE, RUET

---

## 1. Requirements & Process Model

### 1.1 Functional Requirements
- **FR-1 (Task CRUD & Variants):** Users can create, view, edit, complete, reopen, and delete tasks (`standard`, `urgent`, or `recurring` with `recurrence_days`).
- **FR-2 (Recurring Auto-Reschedule):** Completing a `recurring` task automatically creates the next pending occurrence offset by `recurrence_days`.
- **FR-3 (Category Management):** Users can create, list, color-code, and delete task categories with case-insensitive uniqueness validation.
- **FR-4 (Smart Filtering & Sorting):** Users can combine filters (`status`, `priority`, `category_id`, `search`, `overdue_only`) and sort results by `priority` or `due_date`.
- **FR-5 (Notifications & Overdue Alerts):** Task creation, completion, reopening, and overdue checks emit domain events persisted as in-app notifications (and optional webhook dispatches).
- **FR-6 (Productivity Analytics):** The system computes total tasks, completed/pending/overdue counts, completion rate, and priority/category breakdowns.
- **FR-7 (Decorated Exports):** Users can export tasks in `JSON` or `CSV` with optional timestamp and analytics summary headers.
- **FR-8 (Interactive API Docs):** OpenAPI 3.1 schema and Swagger UI (`/docs`) document every endpoint and payload schema.

### 1.2 Non-Functional Requirements
- **NFR-1 (Persistence):** All tasks, categories, and notifications persist across restarts in SQLite (`taskflow.db`) with foreign-key enforcement.
- **NFR-2 (Extensibility):** New task types, filter criteria, notification subscribers, and export decorators can be added without modifying `TaskService` (Open/Closed Principle).
- **NFR-3 (Testability):** Persistence and external HTTP transports are abstracted behind interfaces (`TaskRepository`, `NotificationTransport`) enabling fast unit tests with mocks.
- **NFR-4 (Usability):** Responsive web UI works on desktop and mobile viewports with zero build tooling required.
- **NFR-5 (Reliability & CI):** Automated unit, integration, OpenAPI contract, and headless Chrome Selenium E2E tests execute via GitHub Actions on every push and PR.

### 1.3 User Stories & Use Cases
| ID | User Story | Acceptance Criteria |
|---|---|---|
| US-1 | As a student, I want to create `urgent` and `recurring` tasks so deadlines and weekly chores are tracked automatically. | `UrgentTaskFactory` sets `HIGH` priority and adds `urgent` tag; `RecurringTaskFactory` requires `recurrence_days > 0`. |
| US-2 | As a user, I want to group tasks into colored categories so academic and personal tasks stay separated. | Duplicate category names are rejected; tasks display category badge. |
| US-3 | As a user, I want to combine search, status, and priority filters so I can focus on urgent pending work. | `CompositeFilterStrategy` applies active filters sequentially and sorts via `TaskSortStrategy`. |
| US-4 | As a user, I want automatic notifications when tasks are created, completed, or overdue. | `TaskEventBus` triggers `InAppNotificationObserver`; notifications can be marked read. |
| US-5 | As a developer/evaluator, I want live Swagger/OpenAPI docs and JSON/CSV exports for integration and reporting. | `/docs` serves Swagger UI; `/api/export` returns decorated JSON or CSV. |

**Primary Use Cases:**
1. *UC-1 Manage Task Lifecycle:* Actor submits task form -> `TaskController` validates Pydantic `TaskCreate` -> `TaskService` delegates to `TaskFactoryRegistry` -> `SQLiteTaskRepository` persists -> `TaskEventBus` notifies observers.
2. *UC-2 Query Tasks:* Actor sets filters/sort -> `TaskQueryService` composes `TaskFilterStrategy` objects -> applies `TaskSortStrategy` -> returns ordered list.
3. *UC-3 Export Report:* Actor clicks Export JSON/CSV -> route wraps `JSONTaskExporter`/`CSVTaskExporter` with `TimestampedExportDecorator` and `SummaryHeaderExportDecorator`.

### 1.4 Prototype / Mock-up
The initial UI layout wireframe is saved at [`docs/mockups/ui_wireframe.svg`](mockups/ui_wireframe.svg), mapping the analytics KPI strip, sidebar (Categories + Observer Notifications), task creation form, filter bar, and task cards implemented in `app/static/index.html`.

### 1.5 Chosen Process Model & Justification
**Chosen Model:** **Iterative and Incremental (Agile / Sprint-based)**  
**Justification:** Building the application across five vertical increments (Sprint 1: Core Task/Category CRUD; Sprint 2: Strategy Filtering; Sprint 3: Observer Notifications & Decorator Analytics/UI; Sprint 4: Recurring Tasks & Merge Integration; Sprint 5: Selenium E2E, OpenAPI Contract & CI) allowed each module to be designed with TDD, reviewed via GitHub Pull Requests, and tested end-to-end early. Unlike **Waterfall**, where design flaws are discovered only after full integration, Iterative/Incremental development surfaced and fixed architectural issues early (demonstrated when PR #6 was rejected in favor of the Strategy pattern in PR #7).

---

## 2. Design Patterns & Architecture

TaskFlow uses **four GoF design patterns** spanning all three categories (**Creational, Structural, Behavioral**), plus the Repository pattern:

| Pattern | Category | Problem Solved | Implementation | Rejected Alternative |
|---|---|---|---|---|
| **Factory Method** | Creational | Decouples task creation rules (forcing `HIGH` priority/24h due date on urgent tasks, validating `recurrence_days` on recurring tasks) from `TaskService`. | `TaskFactory`, `StandardTaskFactory`, `UrgentTaskFactory`, `RecurringTaskFactory`, `TaskFactoryRegistry` (`app/patterns/factory.py`) | Giant `if/elif` block or telescoping constructor parameters inside `TaskService.create_task()` (hard to extend without editing service logic). |
| **Decorator** | Structural | Dynamically layers optional metadata (`generated_at` timestamp, `AnalyticsService` summary header) onto base `JSONTaskExporter` or `CSVTaskExporter` outputs. | `TaskExporter`, `ExporterDecorator`, `TimestampedExportDecorator`, `SummaryHeaderExportDecorator` (`app/patterns/decorator.py`) | Static inheritance subclasses (`JSONWithTimestampAndSummaryExporter`, `CSVWithTimestampExporter`, etc.) causing combinatorial class explosion. |
| **Strategy** | Behavioral | Encapsulates interchangeable filtering predicates and sorting orders that can be composed at runtime via `CompositeFilterStrategy`. | `TaskFilterStrategy`, `StatusFilterStrategy`, `PriorityFilterStrategy`, `CategoryFilterStrategy`, `SearchFilterStrategy`, `OverdueFilterStrategy`, `TaskSortStrategy` (`app/patterns/strategy.py`) | Hardcoded inline `if/elif` filter method inside `TaskService` (actually attempted and **rejected in PR #6** for violating OCP/SRP). |
| **Observer** | Behavioral | Decouples task state transitions (`task_created`, `task_completed`, `task_reopened`, `task_overdue`) from downstream notification channels. | `TaskEventBus`, `TaskObserver`, `InAppNotificationObserver`, `WebhookNotificationObserver` (`app/patterns/observer.py`) | Direct calls to `NotificationRepository` and `httpx.post()` inside `TaskService` methods (tight coupling, breaks unit isolation). |

### UML Class Diagram
See [`docs/uml/class_diagram.md`](uml/class_diagram.md) for the full Mermaid UML class diagram covering all entities, repositories, services, and pattern hierarchies.

---

## 3. Software Testing & Coverage

- **Test-Driven Development (TDD):** On feature branches (`feat/task-and-category-modules`, `feat/strategy-filtering`, `feat/observer-notifications`, `feat/analytics-and-ui`), failing unit tests were committed first (`test: ...`), followed by the module implementation (`feat: ...`).
- **Mocking External Dependencies:**
  - `TaskRepository` and `CategoryRepository` mocked with `unittest.mock.MagicMock` in `tests/test_task_and_category_services.py` to test validation and transitions without SQLite I/O.
  - `NotificationTransport` (`httpx` webhook sender) and `NotificationRepository` mocked in `tests/test_notifications_observer.py` to verify HTTP payload construction without network calls.
  - Clock dependency (`today: date`) injected in `OverdueFilterStrategy`, `NotificationService.check_overdue_tasks`, and `AnalyticsService.summarize` for deterministic date testing.
- **Selenium End-to-End Test:** `tests/e2e/test_ui_selenium.py` launches Uvicorn + headless Chrome to verify category creation, task creation, analytics KPI updates, notification badge updates, keyword filtering, task completion (`100%` rate), and task deletion.

### Test & Coverage Summary (Measured via `pytest --cov=app`)
- **Unit, Integration & OpenAPI Contract Tests:** **20 passed** (`0.43s`)
- **Selenium Headless Chrome E2E Test:** **1 passed** (`4.72s`)
- **Total Statement Coverage (`app/`):** **87%** (`758` statements, `100` missed)
  - `app/modules/analytics/service.py`: **100%**
  - `app/modules/notifications/service.py`: **100%**
  - `app/api/schemas.py`: **100%**
  - `app/patterns/decorator.py`: **98%**
  - `app/main.py`: **98%**
  - `app/patterns/factory.py`: **97%**
  - `app/patterns/strategy.py`: **95%**
  - `app/patterns/observer.py`: **89%**

---

## 4. Configuration Management (Git / GitHub)

- **Branch Naming Convention:** `<type>/<short-kebab-topic>` (`feat/...`, `test/...`, `docs/...`).
- **Tracked GitHub Issues:** Issues `#1`–`#4` track the four development sprints.
- **Pull Requests & Reviews:**

| PR | Branch | Outcome | Review Summary |
|---|---|---|---|
| **#5** | `feat/task-and-category-modules` | **Accepted & Merged** | Approved TDD commits, Factory Method, and mocked Repository tests. |
| **#6** | `feat/naive-filtering` | **Rejected & Closed** | Rejected for inline `if/elif` filtering inside `TaskService` (violated OCP/SRP and lacked TDD Strategy tests). |
| **#7** | `feat/strategy-filtering` | **Revised & Merged** | Supersedes PR #6; approved clean `TaskFilterStrategy` and `CompositeFilterStrategy` design. |
| **#8** | `feat/observer-notifications` | **Accepted & Merged** | Approved `TaskEventBus` decoupling and mocked `NotificationTransport` tests. |
| **#9** | `feat/analytics-and-ui` | **Accepted & Merged** | Approved `AnalyticsService`, Decorator exporters, FastAPI routes, and Web UI. |
| **#10** | `feat/overdue-and-recurring` | **Accepted & Merged** | Approved recurring task auto-reschedule and verified merge conflict resolution. |
| **#11** | `test/selenium-e2e-and-ci` | **Accepted & Merged** | Approved Selenium E2E test, OpenAPI contract validation, and GitHub Actions CI. |

### Merge Conflict & Resolution Note
- **Conflict Trigger:** Branches `feat/analytics-and-ui` (PR #9) and `feat/overdue-and-recurring` (PR #10) were both branched from `main` at commit `a6617c3` and concurrently modified `app/modules/tasks/service.py` (at the end of `TaskService`) and `README.md`.
- **Conflict Observed:** After PR #9 merged into `main`, running `git merge main` inside `feat/overdue-and-recurring` produced `CONFLICT (content)` in both `app/modules/tasks/service.py` and `README.md`.
- **Resolution (Commit `f0df906`):** Inspected conflict markers manually, preserved both `schedule_next_occurrence()` (from `feat/overdue-and-recurring`) and `get_status_counts()` (from `main`) in `TaskService`, combined both documentation sections in `README.md`, re-ran the full test suite (`19/19 passed`), and completed the merge commit before opening PR #10.

---

## 5. Self-Directed Learning Tool: Swagger / OpenAPI 3.1

- **Selected Tool:** **Swagger / OpenAPI 3.1** (automated API contract specification and interactive documentation).
- **Reason for Choice:** As TaskFlow exposes 11 REST endpoints across 5 functional modules, keeping API documentation synchronized with code manually is error-prone. OpenAPI provides machine-readable schemas, interactive request/response testing (`/docs`), and automated contract testing.
- **Comparison with Alternative:** Compared against **manual Postman collections / static Markdown API tables**: manual docs drift silently whenever fields or query parameters change, whereas FastAPI + Pydantic generates the OpenAPI 3.1 contract directly from typed code (`app/api/schemas.py`), exports `docs/openapi.json` via `scripts/export_openapi.py`, and lets `tests/test_openapi_contract.py` fail CI if the contract drifts.
- **Real Project Usage:** Tagged endpoints and field examples in `app/api/schemas.py` and `app/api/routes.py`, live Swagger UI linked directly from the Web UI navbar (`/docs`), committed `docs/openapi.json`, and automated contract validation in GitHub Actions CI.

---

## 6. AI Tool Disclosure

Per course policy: AI assistance (Antigravity coding assistant) was used during development to accelerate boilerplate generation, test scaffolding, documentation formatting, and GitHub CLI/API automation. Every architecture decision, design pattern choice, test case, merge conflict resolution, and line of Python/JS code was reviewed and verified through local `pytest`, coverage reports, and headless Chrome Selenium execution.
