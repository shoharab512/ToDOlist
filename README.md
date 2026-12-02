# TaskFlow — Modular To-Do List Application

> **CSE 3206 – Software Engineering Sessional (22 Series)** | Department of Computer Science & Engineering, RUET

TaskFlow is a persistent, extensible To-Do List web application and REST API built following the full Software Development Lifecycle (SDLC), incorporating clean design patterns, Test-Driven Development (TDD) with mocks, Selenium E2E tests, Swagger/OpenAPI documentation, and GitHub Actions CI.

*Initial repository bootstrap — modules and documentation are developed via feature branches and pull requests.*

## Functional Modules
1. Task Management (`app/modules/tasks`)
2. Category & Project Organization (`app/modules/categories`)
3. Smart Filtering & Sorting (`app/modules/filtering`)
4. Notifications & Reminders (`app/modules/notifications`)
5. Analytics & Decorated Exports (`app/modules/analytics`)

## Recurring Tasks & Overdue Automation
- Completing a recurring task automatically schedules its next due occurrence based on `recurrence_days`.
