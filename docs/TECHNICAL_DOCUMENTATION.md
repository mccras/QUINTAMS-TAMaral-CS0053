# TAMaral by QUINTAMS Technical Documentation

**QUINTAMS** is our five-member CS0053 project group. This document describes the submitted system's architecture and API.

Our Project Manager is **Cruzin, Renz Andrei**, with members **Bagaindoc III, Antonio; Estrella, Michael Angelo; Montes, Dessy Rose; and Suliguin, Klark Kent**. See [our team record](TEAM.md).

TAMaral implements student records, task assignment, submission tracking, and progress summaries as a local web application. The browser communicates with a Python REST API, which applies shared domain rules and persists records in SQLite. The application demonstrates software testing, API tools, technical communication, TDD, DDD, and separation of concerns for CS0053.

## Technology and execution

| Component | Implementation |
| --- | --- |
| Runtime | Python 3.11 or later; no third-party runtime packages |
| HTTP adapter | Python `http.server` and `ThreadingHTTPServer` |
| Database | SQLite through Python `sqlite3` |
| Frontend | Local HTML, CSS, JavaScript, and SVG assets |
| Automated tests | Python `unittest`, temporary SQLite databases, and HTTP requests |
| API tool | Importable Postman v2.1 collection |
| Version control | Git; GitHub publication uses the group's own account |

Run `python app.py` from the project directory. Defaults are host `127.0.0.1`, port `8765`, and database `data/tamaral.sqlite3`. The `--host`, `--port`, and `--database` options select alternatives. `--empty` prevents demonstration seeding of a new workspace; it does not erase data. Normal first startup seeds fictitious records. Subsequent starts preserve the existing database.

The app's runtime requires no `pip install`. `requirements.txt` records that fact. The source implements the functionality described in the proposal with standard-library adapters rather than its proposed Flask and pytest tools.

## Architecture

```mermaid
flowchart LR
  Browser[Browser interface] --> HTTP[HTTP adapter]
  HTTP --> Service[Application service]
  Service --> Domain[Domain validation and rules]
  Service --> Repo[SQLite repository adapter]
  Repo --> DB[(SQLite database)]
```

| Module | Responsibility |
| --- | --- |
| `app.py` | Parse startup options and run the local server. |
| `tamaral/domain.py` | Validate data, parse aware timestamps, calculate statuses and completion. |
| `tamaral/service.py` | Coordinate student, task, assignment, submission, and dashboard workflows. |
| `tamaral/repository.py` | Create the schema, execute SQL, and preserve transactional relationships. |
| `tamaral/http.py` | Route HTTP requests, translate errors, and serve static files. |
| `tamaral/seed.py` | Add fictitious demonstration records to a fresh workspace. |
| `static/` | Render the application and call the API. |

The domain has no HTTP or SQLite dependency. The service coordinates use cases instead of embedding business rules in browser event handlers. The HTTP and SQLite adapters handle transport and persistence details. This is a compact application of Clean Architecture; the source does not claim a general plugin framework or enterprise deployment platform.

## Domain model

The central domain concepts are **Student**, **AcademicTask**, **Assignment**, and **Submission**. Student and task identities are persistent. An assignment links one student to one academic task. A submission records the completion timestamp and note for an assignment.

```mermaid
erDiagram
  STUDENT ||--o{ ASSIGNMENT : receives
  ACADEMIC_TASK ||--o{ ASSIGNMENT : creates
  ASSIGNMENT ||--o| SUBMISSION : may_have
  STUDENT {
    integer id PK
    string student_id UK
    string name
    string course
    string section
    string email
  }
  ACADEMIC_TASK {
    integer id PK
    string title
    string subject
    string description
    string priority
    timestamp due_at
  }
  ASSIGNMENT {
    integer student_id FK
    integer task_id FK
  }
  SUBMISSION {
    integer student_id FK
    integer task_id FK
    timestamp submitted_at
    string note
  }
```

The diagram presents the logical entities. Inspect `repository.py` for the exact SQL names and constraints.

## Invariants and validation

- A student's external `student_id` is trimmed, normalized to uppercase, and unique. The numeric `id` is the API resource key; it is distinct from the external code.
- A student requires `student_id`, `name`, `course`, and `section`. Email is optional and must be valid when provided.
- Student IDs contain 3 to 32 letters, digits, underscores, or hyphens and begin with a letter or digit. Names contain 2 to 100 characters, courses 1 to 80, and sections 1 to 40.
- A task requires a title, subject, and deadline. Priority is `low`, `medium`, or `high`, defaulting to `medium`. Titles contain 3 to 120 characters, subjects 1 to 80, and descriptions no more than 2,000.
- Assigned student IDs are unique positive integers. A task can have zero assignments.
- One student-task pair can have at most one assignment and one recorded submission. Recording another timestamp updates that submission rather than adding another completed item.
- A submission must refer to an existing assignment. A future submission timestamp is rejected.
- Datetimes must be timezone-aware. API timestamps are normalized to UTC; the interface displays and collects Asia/Manila, UTC+08:00, time.
- Deleting a student or task removes its associated assignments and submissions transactionally. Other student and task records remain intact.
- Updating task assignments preserves submissions for retained students and removes records for students no longer assigned.

## Status and completion rules

Given deadline `due_at`, optional submission `submitted_at`, and current time `now`:

```text
if submitted_at exists:
    submitted_at <= due_at  -> submitted
    submitted_at > due_at   -> late
otherwise:
    now <= due_at           -> pending
    now > due_at            -> overdue
```

The exact deadline is inclusive for on-time submission. Completion is `round(completed / assigned * 100, 1)`; zero assignments produce `0.0`. Both on-time and late submissions count as completed. Dashboard `pending_total` includes every unsubmitted assignment, including overdue assignments; `overdue_total` is a subset of it. `late_total` is a subset of `submitted_total`.

Status is derived from timestamps, rather than stored as an independent field that could contradict them. Editing a task's deadline can therefore change the derived status of an existing submission.

## REST API conventions

Base URL: `http://127.0.0.1:8765`. Send JSON with `Content-Type: application/json` for JSON request bodies.

Success responses contain `data`:

```json
{"data": {"status": "ok", "app": "TAMaral"}}
```

Errors contain `error` with a machine-readable `code` and a readable `message`:

```json
{"error": {"code": "validation_error", "message": "A required value is missing."}}
```

The message above illustrates the shape; exact validation messages depend on the failed rule.

| HTTP status | Meaning |
| --- | --- |
| 200 | Successful retrieval, update, or deletion |
| 201 | Student or task created |
| 400 | Invalid input, invalid JSON, or invalid timestamp |
| 403 | A mutating browser request has a disallowed origin |
| 404 | Resource, assignment, or route not found |
| 405 | Method not supported for a route |
| 409 | Unique student ID conflicts with an existing record |
| 413 | JSON request body exceeds the server's size limit |
| 415 | Request body uses an unsupported content type |

### Health and summary

| Method | Path | Result |
| --- | --- | --- |
| GET | `/api/health` | Application health and name. |
| GET | `/api/dashboard` | Real counts, completion percentage, and upcoming tasks. |

Dashboard data includes `students_total`, `tasks_total`, `assignments_total`, `submitted_total`, `pending_total`, `overdue_total`, `late_total`, `completion_percentage`, and `due_soon`.

### Student resources

| Method | Path | Request or result |
| --- | --- | --- |
| GET | `/api/students?q=Alex` | Array of matching students; omit `q` to list all. |
| GET | `/api/students/{id}` | One student with its profile and progress data. |
| POST | `/api/students` | Create a student from the fields below. |
| PUT | `/api/students/{id}` | Replace the editable student profile fields. |
| DELETE | `/api/students/{id}` | Delete the student and dependent records after client confirmation. |

Example create or update body:

```json
{
  "student_id": "TAM-2026-009",
  "name": "Alex Demo",
  "course": "BS Information Technology",
  "section": "TX21",
  "email": "alex.demo@example.com"
}
```

Returned student objects include the editable fields, numeric `id`, `created_at`, `assigned_count`, `submitted_count`, and `completion_percentage`. Search matches a name or external student code.

### Academic task resources

| Method | Path | Request or result |
| --- | --- | --- |
| GET | `/api/tasks?q=API` | Array of matching tasks; omit `q` to list all. |
| GET | `/api/tasks/{id}` | One task with its assignment and progress data. |
| POST | `/api/tasks` | Create a task and its student assignments. |
| PUT | `/api/tasks/{id}` | Update task fields and replace its assignment selection. |
| DELETE | `/api/tasks/{id}` | Delete the task and dependent records. |

Example create or update body:

```json
{
  "title": "API Test Journal",
  "subject": "CS0053",
  "description": "Save actual request and response evidence.",
  "priority": "high",
  "due_at": "2026-11-27T23:00:00+08:00",
  "student_ids": [1, 2]
}
```

Use numeric IDs that actually exist in the target database. Returned tasks include numeric `id`, normalized `due_at`, `student_ids`, `assigned_count`, `submitted_count`, and `completion_percentage`.

### Submission resources

| Method | Path | Request or result |
| --- | --- | --- |
| GET | `/api/submissions` | Every assignment, including unsubmitted assignments and derived status. |
| PUT | `/api/submissions` | Record, update, or reset a submission for an existing assignment. |

Record or update:

```json
{
  "student_id": 1,
  "task_id": 1,
  "submitted_at": "2026-11-27T22:45:00+08:00",
  "note": "Submitted the final journal."
}
```

The timestamp must not be in the future at the time of the request. Reset:

```json
{
  "student_id": 1,
  "task_id": 1,
  "submitted_at": null,
  "note": ""
}
```

List rows include numeric `student_id`, `task_id`, `student_name`, `student_code`, `task_title`, `subject`, `due_at`, optional `submitted_at`, `note`, and `status`. A reset preserves the assignment. A request for an unassigned pair returns 404.

## Test design and evidence

Unit tests target domain rules such as ID normalization, invalid fields, timezone requirements, exact-deadline status, and completion boundaries. Integration tests exercise SQLite persistence, uniqueness, assignment changes, cascading deletion, and transaction behavior. HTTP tests exercise the public API with valid and invalid requests rather than calling only internal functions.

The TDD evidence records a genuine failing test run before the selected rule implementation, followed by passing and refactored runs. See the saved `evidence/tdd/` files and actual Git commits. The chronology does not claim that every line of the application was written using TDD.

The Postman collection tests create/read/update/delete behavior, duplicate-ID errors, assignment and submission workflows, dashboard effects, reset behavior, and missing-resource errors. It creates unique temporary records and removes them in its final requests. Run the saved collection order so dependent IDs are available.

Consult [the actual test report](../evidence/TEST_REPORT.md) for executed commands, results, timestamps, and screenshots. Do not infer a passing result from this documentation or from the presence of a collection file.

## Reliability and operational boundaries

SQLite foreign keys and transactions preserve relationships and prevent orphan records during supported workflows. Use one server process per database for the intended classroom workflow. Stop the application before copying a database backup. Tests use temporary files rather than modifying the demonstration database.

The local application does not implement user accounts, authorization roles, uploaded coursework, email reminders, or institutional single sign-on. It is intended for trusted local use; keep its default loopback bind. Public deployment would require a production hosting design and access controls beyond the course demonstration scope.

## Maintenance

1. Reproduce a defect with a focused test.
2. Change the relevant domain rule or adapter while preserving the public contract.
3. Run the automated suite and the API collection.
4. Exercise the affected browser workflow.
5. Update the manual, API reference, and evidence where behavior changed.
6. Commit the real change and its verification in Git.

Before final submission, run the README from a fresh extracted copy, verify persistent restart behavior, and ensure the submitted source matches the recorded results.
