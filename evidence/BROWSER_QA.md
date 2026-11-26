# TAMaral live browser verification

Execution date: November 26, 2026, Asia/Manila.

These checks were performed against the real running application through the connected in-app browser, using its visible page controls and accessibility snapshots. They were not executed against mocked API responses. The server was `http://127.0.0.1:8766/`, with a separate disposable database at `work/frontend-qa.sqlite3`. The deliverable application's normal database was not used for this browser test.

## Observed baseline

- Students: **8**
- Quests: **6**
- Assigned student–quest pairs: **38**
- Submitted assignments, including late work: **25**
- Remaining assignments: **13**
- Overall completion: **65.8%**
- On-time submissions: **20**
- Late submissions: **5**
- Overdue assignments: **3**

The sample identities and activity supplied with the application are fictional.

## Executed workflows and actual observations

| ID | Browser action | Actual observation | Result |
| --- | --- | --- | --- |
| UI-01 | Open Mission Control on the running server. | Dashboard, statistics, upcoming deadlines, course distribution, and connection indicator loaded from the backend. Baseline totals matched the values above. | Pass |
| UI-02 | Add student `UI-2026-001`, `QA Aurora Vale`, course `BS Computer Science`, section `QA01`, email `qa.aurora@example.test`. | Student appeared in the directory and the sidebar count increased from 8 to 9. | Pass |
| UI-03 | Edit the disposable student's section to `QA02`. Search for `UI-2026-001`. | One matching student remained visible with section `QA02`, zero assignments, and 0% progress. | Pass |
| UI-04 | Search for `no-such-learner-qa`. | Directory showed `No students found.` and zero results. Existing data was unaffected. | Pass |
| UI-05 | Create quest `QA Aurora Orbit`, subject `UI-QA`, priority high, deadline November 27, 2026, 11:00 PM in Asia/Manila; assign only the disposable student. | Quest count increased from 6 to 7. The new quest displayed `0 of 1 submissions`, 0% progress, and the assigned student's avatar. | Pass |
| UI-06 | Use the quest's `View submissions` button. Record a submission through the form and add a test note. | Checkpoint filtered to that quest and showed the student with an `On time` badge and Edit/Reset controls. | Pass |
| UI-07 | Open Tamaraw Trail and search for the disposable student. | Trail displayed 100%, `1 of 1` completed, zero late submissions, and `All milestones reached`. | Pass |
| UI-08 | Return to Mission Control after the submission. | Dashboard displayed 9 students, 7 quests, 26 submitted, 13 remaining, and **66.7%** completion, consistent with 26/39 assigned pairs. | Pass |
| UI-09 | Edit the quest title to `QA Aurora Orbit Revised`, keeping the same selected student. | The quest retained its recorded submission and displayed `1 of 1 submissions`, 100%, and `Complete`. | Pass |
| UI-10 | Filter the searched quest to Completed; then choose low priority; then restore high priority. | Completed returned one quest, mismatched low priority returned zero, and restoring high priority exposed the completed quest again. | Pass |
| UI-11 | Open the recorded submission's reset confirmation and choose `Reset to pending`. | Timestamp and note were cleared through the backend. The assignment remained, with a `Pending` badge and a Record action. | Pass |
| UI-12 | Open quest deletion confirmation and cancel. | The quest remained visible, and keyboard focus returned to its delete control. | Pass |
| UI-13 | Confirm deletion of the disposable student. | Student count returned to 8. The disposable quest remained and displayed `0 of 0 submissions` with no assigned students. Other learners remained present. | Pass |
| UI-14 | Confirm deletion of the disposable quest. | Quest count returned to 6. Dashboard returned to the original 25/38 submitted assignments and 65.8% completion. | Pass |
| UI-15 | At a 390 × 844 responsive viewport, open the mobile navigation and navigate to Student Grove. | Mobile menu opened and closed through its controls. The page remained within the viewport; the directory table had its own horizontal scroll region. | Pass |
| UI-16 | In the mobile Add student dialog, submit existing ID `2026-0001` with test details. | Backend validation appeared inside the dialog: `That student ID already exists.` The dialog stayed open with values preserved. Student count remained 8. | Pass |
| UI-17 | Press Escape from the mobile student dialog. | The native dialog closed and focus returned to `Add student`. | Pass |
| UI-18 | Reload after final frontend refinements and inspect form constraints and confirmations. | Student ID maximum 32; email maximum 120; quest title maximum 120; description maximum 2000; submission note maximum 1000. Single result label read `1 student`; quest confirmation labels were `Keep quest` and `Delete quest`. | Pass |
| UI-19 | Inspect browser error logs after the workflows and final reload. | Browser console error list was empty (`[]`). | Pass |

## Visual and responsive observations

The live desktop preview was inspected at a browser viewport width of **1280 CSS pixels**. Its document width was **1265 pixels**, leaving space for the scrollbar without horizontal page overflow. The mobile viewport was **390 × 844**; document width was **375 pixels**, again without horizontal page overflow.

The desktop dashboard and mobile dashboard were visually inspected. The interface rendered its emerald glass panels, gold controls, custom tamaraw crest, progress ring, and text without overlap or missing assets. The mobile student dialog used a single-column layout and remained scrollable. The browser viewport override was reset after testing.

Screenshots were displayed by the connected browser during these checks. A genuine pre-QUINTAMS dashboard capture was later exported unchanged to `screenshots/dashboard.jpg` (739 × 1462). It records the tested interface before the group branding update. The QUINTAMS layout and group panel were inspected separately during final verification. The browser actions and observations above remain the retained workflow record.

## Scope

These are browser workflow checks, separate from the automated unit, integration, HTTP/API, and Postman collection results elsewhere in `evidence/`. The mobile checks used a responsive browser viewport, not a physical phone. They do not establish compatibility with every browser or device. The disposable student and quest created for this run were deleted through the application, returning the QA database to its original counts.


## QUINTAMS branding verification

After the group branding update, the live app was reloaded at a 1280 × 900 viewport. The browser title read `Mission Control · TAMaral by QUINTAMS`; the sidebar, header, hero, and footer identified QUINTAMS. The hero read `Five Tamaraws. One FEUture.`. The About QUINTAMS button opened a dialog with five suggested responsibility areas, and Back to our workspace closed it and returned focus to the group button. Baseline data remained eight students, six tasks, and 25/38 completed assignments (65.8%).
