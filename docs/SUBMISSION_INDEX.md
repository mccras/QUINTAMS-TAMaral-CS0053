# QUINTAMS CS0053 Final Project Submission Index

**Project:** TAMaral Student Information and Academic Task Management System  
**Group:** QUINTAMS  
**Deadline:** Friday, November 27, 2026 at 11:00 PM

This index maps the nine required deliverables to the application, documentation, and retained evidence in this submission folder. Paths in the table start at the folder containing `app.py` and `README.md`.

## Five member roster

| Name | Assigned position |
| --- | --- |
| Cruzin, Renz Andrei | Project Manager |
| Bagaindoc III, Antonio | Backend Developer |
| Estrella, Michael Angelo | API and Database Developer |
| Montes, Dessy Rose | UI/UX Designer and Frontend Developer |
| Suliguin, Klark Kent | QA Tester and Documentation Lead |

The [team record](TEAM.md) lists the confirmed positions. Assigned positions and proposed speaking areas are separate from each person's actual development contributions, which belong in the [deliverable checklist](DELIVERABLE_CHECKLIST.md).

## Editable Word documents

The [complete Word documentation](QUINTAMS_Complete_Documentation.docx) combines the user manual, technical documentation, team record, demonstration guide, and test report. Separate Word files are also included: [manual](TAMaral_User_Manual.docx), [technical documentation](TAMaral_Technical_Documentation.docx), [team record](QUINTAMS_Team_Record.docx), [demonstration guide](QUINTAMS_Demonstration_Guide.docx), and [test report](../evidence/TAMaral_Test_Report.docx).

## Nine required deliverables

| No. | Required deliverable | Included files and recorded status |
| --- | --- | --- |
| 1 | Functional software application and complete source code | [app.py](../app.py), [tamaral](../tamaral/), [static](../static/), [requirements.txt](../requirements.txt), [start.bat](../start.bat), and [start.sh](../start.sh). Real SQLite persistence and REST endpoints are implemented. The application uses Python's standard library and runs locally. |
| 2 | GitHub repository link with commit history | [Public GitHub repository](https://github.com/mccras/QUINTAMS-TAMaral-CS0053), [commit history](https://github.com/mccras/QUINTAMS-TAMaral-CS0053/commits/main/), and [repository link file](../GITHUB_REPOSITORY.txt). The genuine development history includes the selected TDD commits listed below. |
| 3 | README.md | [README.md](../README.md): requirements, startup, features, test commands, API checks, and project structure. |
| 4 | User Manual | [Editable manual](USER_MANUAL.md) and [PDF manual](TAMaral_User_Manual.pdf). |
| 5 | Technical Documentation | [Editable technical documentation](TECHNICAL_DOCUMENTATION.md) and [PDF technical documentation](TAMaral_Technical_Documentation.pdf): architecture, entities, database rules, endpoint methods, request fields, and responses. |
| 6 | Unit Testing and Integration Testing results | [Test report](../evidence/TEST_REPORT.md), [PDF report](../evidence/TAMaral_Test_Report.pdf), [test case matrix](../evidence/TEST_CASES.md), [Python JSON results](../evidence/automated-tests.json), [Python console output](../evidence/automated-tests.txt), [JUnit XML](../evidence/junit.xml), and [frontend results](../evidence/frontend-tests.json). Actual results: **61 Python tests plus 4 JavaScript markup tests passed**, with no failures. |
| 7 | API Testing evidence using Postman | [Postman collection](../postman/TAMaral.postman_collection.json) and [execution instructions](../postman/README.md), with [offline API report](../evidence/API_TEST_REPORT.html), [Newman JSON](../evidence/newman.json), [console output](../evidence/newman.txt), and [JUnit XML](../evidence/newman.xml). The actual Newman run executed **20 requests and 41 passing assertions**. |
| 8 | Evidence of TDD implementation | [Red run](../evidence/tdd/01-red.txt), [green run](../evidence/tdd/02-green.txt), and [refactor run](../evidence/tdd/03-refactor.txt), supported by genuine source commits `6a60412`, `9db1bff`, and `4c3ff7a`. |
| 9 | Final system demonstration and presentation | [Demonstration script](DEMO_SCRIPT.md) and [PDF demonstration guide](QUINTAMS_Demonstration_Guide.pdf) are present. [Editable PowerPoint](../presentation/QUINTAMS_TAMaral_Presentation.pptx) and [PDF slide deck](../presentation/QUINTAMS_TAMaral_Presentation.pdf) are included, with nine reviewed slides. The five members must deliver the live presentation or record the instructor-requested video. |

## Actual testing evidence at a glance

| Evidence type | Recorded result | Supporting record |
| --- | --- | --- |
| Domain unit tests | 24 passed | `evidence/automated-tests.json` |
| SQLite service integration tests | 21 passed | `evidence/automated-tests.json` |
| Live HTTP black-box tests | 16 passed | `evidence/automated-tests.json` |
| JavaScript markup regression tests | 4 passed | `evidence/frontend-tests.json` and `evidence/frontend-tests.txt` |
| Postman collection through Newman | 20 requests; 41 passing assertions; no run failures | `evidence/newman.json` |
| Live browser workflow checks | 19 observed passes before QUINTAMS branding, with later branding checks described separately | `evidence/BROWSER_QA.md` and `evidence/TEST_REPORT.md` |
| Fresh extraction and restart persistence | Passed | `evidence/PACKAGE_SMOKE_TEST.md` |

The 65 Python and JavaScript tests are separate from the 41 API assertions; requests, assertions, and manual browser checks are not combined into an inflated test count. The TDD red stage ran 24 methods and recorded 49 error events, including subtests. The green and refactor stages each passed all 24 methods.

The API evidence comes from **Newman 6.2.3**, Postman's command-line collection runner; it is not a Postman GUI screenshot. If the instructor requires a Postman GUI image, run the supplied collection in Postman and retain the actual result screenshot. The exported [dashboard capture](../evidence/screenshots/dashboard.jpg) is a real **739 by 1462** image from before QUINTAMS branding and is labeled accordingly in the test report.

## Where to start

1. Follow [README.md](../README.md) and launch `start.bat` on Windows, or run `python app.py` from the submission folder.
2. Open the local address printed by the launcher, normally `http://127.0.0.1:8765`.
3. Use the [manual](USER_MANUAL.md) to rehearse student, quest, submission, search, and progress workflows.
4. Open [API_TEST_REPORT.html](../evidence/API_TEST_REPORT.html) directly in a browser to inspect the retained request results offline.
5. Follow the [demonstration script](DEMO_SCRIPT.md), confirm each member can explain their work, and check the [submission checklist](DELIVERABLE_CHECKLIST.md).

## Folder organization

```text
Submission folder/
  app.py                    Application entry point
  README.md                 Installation and running instructions
  start.bat / start.sh      Local launchers
  requirements.txt          Python dependency statement
  tamaral/                  Domain, application, HTTP, SQLite, and seed source
  static/                   Green and gold interface assets
  tests/                    Python unit, integration, and HTTP tests
  scripts/                  Test reporting and frontend regression scripts
  docs/                     Manuals, technical documentation, team and submission records
  evidence/                 Actual saved test results and labeled screenshot
  postman/                  Collection and API rerun instructions
  presentation/             Editable PowerPoint, PDF slides, and validation record
```

The application creates its SQLite database under `data/` on first run. Generated runtime databases, scratch folders, caches, and duplicate source archives do not need to be submitted as source deliverables.
