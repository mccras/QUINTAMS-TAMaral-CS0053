# TAMaral by QUINTAMS Testing Report

## Recorded results

| Check | Actual result | Evidence |
| --- | --- | --- |
| Domain unit tests | 24 passed | `automated-tests.json`, `automated-tests.txt`, `junit.xml` |
| SQLite service integration tests | 21 passed | Same automated report |
| Live HTTP black-box tests | 16 passed | Same automated report |
| Python suite total | 61 passed; 0 failures; 0 errors; 0 skipped | `python scripts/run_tests.py` |
| Postman collection executed through Newman | 20 requests; 41 assertions; 0 failed assertions; 0 run failures | `newman.json`, `newman.txt`, `newman.xml`, `API_TEST_REPORT.html` |
| Frontend markup regression checks | 4 passed; 0 failed | `frontend-tests.json`, `frontend-tests.txt` |
| Live browser workflow checks | 19 observed passes | `BROWSER_QA.md` |

Automated suite timestamp: **2026-11-26T00:31:25.679289+00:00 UTC**. Runtime: Python **3.12.14**, Windows. Recorded suite duration: **7.5363 seconds**.

API collection run began **2026-11-26T00:12:40.411000+00:00 UTC** and ended **2026-11-26T00:12:44.019000+00:00 UTC**. Newman runtime version: **6.2.3**. Mean response time was **52.7 ms**, with observed minimum **15 ms** and maximum **137 ms**. These timings describe this local run and are not load-test results.

## What the automated checks establish

The domain tests cover normalization, required fields, malformed values, unique assignment inputs, timezone handling, exact deadline boundaries, and completion calculations. The SQLite tests use real database files to check CRUD, persistence after reopening, unique assignment constraints, retained submissions after task editing, cascading deletion, and dashboard totals.

An integration test injects a SQLite deletion failure through a trigger and verifies that the complete operation rolls back, preserving the student, assignment, submission, and other students' data. HTTP tests use an actual threaded localhost server to verify successful student/task/submission workflows, 400/403/404/405/409/413/415 responses, invalid JSON, future submission rejection, same-origin writes, security headers, and blocked source/database traversal.

## Genuine TDD sequence

| Stage | Source commit | Actual recorded outcome | Saved run |
| --- | --- | --- | --- |
| Red | `6a60412` | 24 test methods ran against deliberately unimplemented domain functions; 49 error events were recorded, including subtest errors. | `tdd/01-red.txt` |
| Green | `9db1bff` | All 24 domain test methods passed after implementation. | `tdd/02-green.txt` |
| Refactor | `4c3ff7a` | All 24 domain test methods still passed after refactoring. | `tdd/03-refactor.txt` |

The red-stage count is 49 error events, not 49 separate test methods. These commits and logs preserve the actual test-first cycle for the selected domain rules.

## Browser verification and screenshot provenance

The 19 checks in `BROWSER_QA.md` were performed on the real application before QUINTAMS group branding was added. They cover student and quest creation/editing/deletion, submission recording/reset, progress updates, searching/filtering, duplicate-ID feedback, mobile navigation, dialog cancellation/focus, and an empty browser console error list. The responsive mobile check used a **390 by 844 browser viewport**, rather than a physical phone.

After group branding was added, the desktop was separately checked at **1280 by 900**: the QUINTAMS name, document title and hero appeared; the About QUINTAMS dialog presented five suggested roles, closed correctly, and returned focus to its opener. These observations are separate from the earlier 19 workflow checks.

`evidence/screenshots/dashboard.jpg` is an exported **739 by 1462** real dashboard capture from **before QUINTAMS group branding**. The final QUINTAMS layout and group dialog were checked separately as described above; the exported image records the earlier workflow verification.

## API evidence and reproduction

The supplied `postman/TAMaral.postman_collection.json` contains the actual request scripts and assertions. It was executed by Newman, Postman's command-line collection runner. `API_TEST_REPORT.html` presents the observed request names, methods, response status codes, response times, and assertion outcomes from `newman.json`. No Postman desktop or web GUI screenshot is claimed.

Run the automated suite from the application folder:

```text
python scripts/run_tests.py
```

Rerun the saved collection against a disposable test database. The API reference and postman/README.md give the steps.

## Scope and remaining submission items

These records establish the outcomes observed in the stated local environment. They do not establish compatibility with every browser or device, production multi-user security, or load performance. The recorded run timestamps remain the authority for when each automated check was performed; subsequent visual branding checks are described separately above.

Source and development history are available in the public repository at https://github.com/mccras/QUINTAMS-TAMaral-CS0053. The package retains the genuine local commit history. The confirmed five-member QUINTAMS roster is included in docs/TEAM.md; individual contributions can be recorded in the deliverable checklist.



## Package and roster checks

The fresh-extraction startup and restart-persistence checks passed; see PACKAGE_SMOKE_TEST.md. After the confirmed roster was added, JavaScript syntax and live HTTP source checks passed for all five exact names, one Project Manager label, and four Member labels. That final text-only roster update did not change the previously verified API or database rules.


## Canonical completion regression

Four Node.js markup unit tests execute the actual dashboard, student directory, quest card, and trail view functions with a valid 1-of-80 assignment fixture. Each verifies that the UI displays the server's canonical 1.2% value instead of recalculating it as 1.3%. The Python domain test also checks that rounding boundary. Run `node scripts/test_frontend.cjs` to reproduce the four frontend checks. Combined with the 61 Python tests, 65 automated tests passed. These are markup unit tests, separate from live browser workflow verification.
