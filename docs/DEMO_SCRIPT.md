# QUINTAMS TAMaral Demonstration Script

We are **QUINTAMS**, the five-member group presenting **TAMaral**. Cruzin, Renz Andrei is our Project Manager. The speaking plan below is a proposed division for our presentation; we will align it with each member's completed work.

## Prepare the demonstration

1. Use a separate database so a rehearsal does not change records you want to keep: `python app.py --database data/presentation.sqlite3`.
2. Open TAMaral in the browser and confirm the server is running.
3. Keep the actual test report, Git history, and Postman collection ready.
4. If showing API tests, run them against the same server and display the real results.
5. Rehearse the entire flow once with all five members.

## QUINTAMS five member speaking plan

| Group member | Suggested speaking area | Explain using their actual contribution |
| --- | --- | --- |
| Cruzin, Renz Andrei - Project Manager | Purpose and Mission Control | Problem, requirements, counts, scope, and coordination work. |
| Bagaindoc III, Antonio - Backend Developer | Student Grove | Student CRUD, validation, uniqueness, and persistence. |
| Estrella, Michael Angelo - API and Database Developer | Quest Board and submissions | Assignments, deadlines, submission updates, and API behavior. |
| Montes, Dessy Rose - UI/UX Designer and Frontend Developer | Interface and Tamaraw Trail | Green and gold design, navigation, responsive behavior, and progress. |
| Suliguin, Klark Kent - QA Tester and Documentation Lead | Testing, architecture, and evidence | Real tests, selected TDD cycle, documentation, Git, and limitations. |

## Suggested presentation sequence

### Introduce the project

Introduce the group as **QUINTAMS** and state the full title: **TAMaral Student Information and Academic Task Management System**. Explain that TAMaral combines *Tamaraw* and *aral*. Our goal is to keep student records, academic tasks, and submission progress consistent in one local workspace.

Point out that the interface is FEU-inspired; it is not an official university system.

### Show live counts

Open Mission Control. Explain the difference between a student, a task, and a student-task assignment. Explain that pending includes overdue and that completion includes both on-time and late submissions.

### Demonstrate student CRUD and validation

1. Add a fictitious student with a new external ID.
2. Try the same ID again and show the actual duplicate error.
3. Search for the student.
4. Edit the course or section and save.
5. Refresh the browser to show that saved data remains.

### Demonstrate tasks and submissions

1. Create a task with a visible deadline and assign the new student.
2. Open Submission Checkpoint and locate that assignment.
3. Record a valid submission timestamp and note.
4. Show its status and the updated trail and dashboard.
5. Edit the timestamp or reset the submission to demonstrate that the counts update.
6. Explain what happens when a student is removed from a task or a deadline is changed.

Use a past deadline and a later past submission timestamp to demonstrate late work without entering a future submission.

### Demonstrate deletion and relationships

Delete the temporary student after reading the confirmation. Show that the student's assignments and submissions disappear while unrelated students and the task remain. Delete the temporary task when finished. Do not delete records another group member needs for their part of the presentation.

### Present actual verification

Run or open the recorded automated results. Show at least one domain test, one database integration test, and one public HTTP/API check. Display the selected TDD red, green, and refactor evidence and the real commit order. If Postman or Newman was run, show its actual request assertions and report, not only the collection definition.

Explain the separation between domain rules, application workflows, HTTP routing, and SQLite persistence. Use the architecture and entity diagrams in the technical documentation.

### Close with scope

State the implemented boundaries: local trusted use, no authentication, and timestamp-and-note submissions rather than file uploads. Each member should identify the code, tests, or documentation they actually contributed and answer questions about that work.

## Questions every member should be ready to answer

- Why are numeric database IDs different from the external student code?
- How are duplicate students and duplicate submissions prevented?
- What happens at the exact deadline?
- Why does pending include overdue?
- Which records are removed when deleting a student or task?
- What does a failing test prove in the saved TDD cycle?
- How can the app be started from a fresh copy?
- Where are user data and actual test evidence stored?
