# TAMaral by QUINTAMS

**Student Information and Academic Task Management System**

**QUINTAMS** is our five-member CS0053 project group. We present TAMaral as our academic workspace.

| Name | Assigned position |
| --- | --- |
| Cruzin, Renz Andrei | Project Manager |
| Bagaindoc III, Antonio | Backend Developer |
| Estrella, Michael Angelo | API and Database Developer |
| Montes, Dessy Rose | UI/UX Designer and Frontend Developer |
| Suliguin, Klark Kent | QA Tester and Documentation Lead |

See [our team record](docs/TEAM.md). These positions assign project responsibilities; everyone's actual implementation, testing, and documentation contributions remain to be documented.

TAMaral combines *Tamaraw* and *aral* in an FEU-inspired workspace for student records, academic tasks, and submissions. Its glossy emerald and gold interface includes Mission Control, Student Grove, Quest Board, Submission Checkpoint, and Tamaraw Trail.

This is a local, working CS0053 project. It stores data in SQLite and exposes a REST API. It uses Python's standard library, so no package download or account is needed to run the app. The earlier proposal suggested Flask and pytest; the implemented version uses `http.server`, `sqlite3`, and `unittest` instead. Domain rules remain independent of the web server and database.

## Quick start

Requirements: Python 3.11 or later and a modern web browser.

```bash
python --version
python app.py
```

Open [TAMaral on localhost](http://127.0.0.1:8765). On Windows, `start.bat` runs the same command. On macOS or Linux, use `sh start.sh` or `python3 app.py`.

The first run creates `data/tamaral.sqlite3` and seeds fictitious demonstration records. Refreshing the browser or restarting the app preserves changes. Close the server with `Ctrl+C`.

To create a separate blank workspace:

```bash
python app.py --empty --database data/blank.sqlite3
```

To choose a different local port:

```bash
python app.py --port 8766
```

`--empty` controls seeding of a new database; it does not erase an existing database. The default host is `127.0.0.1`. Keep that setting for classroom demonstrations and personal use.

## What works

| Area | Functionality |
| --- | --- |
| Student Grove | Add, view, search, edit, and delete students; validate required fields and unique student IDs. |
| Quest Board | Create, edit, search, and delete academic tasks; assign students, subjects, priorities, and deadlines. |
| Submission Checkpoint | Record or update a submission, add a note, reset a submission, and inspect deadline status. |
| Mission Control | View real counts, completion, pending work, overdue work, and approaching deadlines. |
| Tamaraw Trail | Inspect each student's assigned work and completion progress. |
| REST API | Student and task CRUD, assignment/submission workflows, dashboard summaries, and health check. |

All status calculations use the same domain rules. The interface displays dates in Asia/Manila, UTC+08:00; API timestamps must contain a timezone offset and are normalized to UTC for storage. An on-time or late submission counts as completed. Unsubmitted overdue work remains included in the pending total.

## Run the tests

From this directory:

```bash
python -m unittest discover -s tests -v
python scripts/run_tests.py
```

Optional frontend regression checks use Node.js and no packages: `node scripts/test_frontend.cjs`.

The first command runs the automated suite directly. The second creates the packaged evidence reports. Tests use isolated temporary databases rather than your normal workspace.

The recorded results are **65 passing automated tests** (61 Python tests and 4 frontend markup tests) and **41 passing API assertions across 20 requests**. The package also includes 19 observed browser workflow checks and the selected TDD cycle.

See [the actual test report](evidence/TEST_REPORT.md) for recorded commands, results, and evidence paths. Saved evidence describes the tested source state; rerun the checks after changing the app.

## API checks in Postman

1. Start the app on port 8765.
2. Import [the TAMaral collection](postman/TAMaral.postman_collection.json) into Postman.
3. The collection variable `baseUrl` defaults to `http://127.0.0.1:8765`.
4. Run the collection in its saved order. It creates its own unique test student and task, verifies success and error responses, then removes those records.
5. Save your actual collection results and screenshots for the course submission.

The collection can also run through Newman where installed:

```bash
newman run postman/TAMaral.postman_collection.json
```

The app itself does not require Postman or Newman. A collection file alone is not evidence that Postman tests ran; consult the test report for the actual checks included in this package.

## Project files

```text
TAMaral/
  app.py                    Local server entry point
  tamaral/
    domain.py               Validation, time, status, and completion rules
    service.py              Application workflows
    repository.py           SQLite storage adapter and schema
    http.py                 REST and static-file HTTP adapter
    seed.py                 Fictitious demonstration records
  static/                   Offline HTML, CSS, JavaScript, and SVG assets
  tests/                    Unit, integration, and HTTP tests
  scripts/                  Repeatable validation and evidence tools
  docs/                     User manual, technical documentation, and demo guide
  postman/                  Importable Postman collection
  evidence/                 Actual saved test and TDD evidence
  data/                     Local runtime database, excluded from Git
```

## Documentation

- [User Manual](docs/USER_MANUAL.md) and [printable PDF](docs/TAMaral_User_Manual.pdf)
- [Technical Documentation and API Reference](docs/TECHNICAL_DOCUMENTATION.md) and [printable PDF](docs/TAMaral_Technical_Documentation.pdf)
- [Demonstration Script](docs/DEMO_SCRIPT.md)
- [Deliverable Checklist](docs/DELIVERABLE_CHECKLIST.md)
- [Actual Testing Report](evidence/TEST_REPORT.md), [executed test-case matrix](evidence/TEST_CASES.md), and [API run report](evidence/API_TEST_REPORT.html)

## GitHub and team submission

Keep the genuine local Git history supplied with this project. QUINTAMS must publish through the group's own GitHub account; no remote repository or contributor identity is invented here. After creating an empty repository in your account, add its actual URL as `origin` and push the existing branch. If an `origin` already exists, inspect it before changing anything.

```bash
git status
git log --oneline
git remote -v
git remote add origin <YOUR_REPOSITORY_URL>
git push -u origin HEAD
```

Record the real repository URL and each listed member's actual contributions in the submission checklist. Each member should make and understand their contributions. Keep each contribution linked to its actual development history.

## Scope and limitations

TAMaral is a local academic demonstration for a trusted user or group. It has no authentication, role-based authorization, online student portal, file-upload submission storage, email notifications, or institutional integration. A submission records a timestamp and note; it does not upload coursework. Use sample data for presentations. The included HTTP server is intended for local development and demonstration, not public hosting.

Back up the SQLite file while the server is stopped. To start over, create a new database path rather than deleting records or overwriting an existing database you need to preserve.
