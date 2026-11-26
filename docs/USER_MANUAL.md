# TAMaral by QUINTAMS User Manual

We are **QUINTAMS**, the five-member group presenting TAMaral. Our application helps a local project group maintain student records, assign academic tasks, and track submissions. This manual covers its core workflows and explains the counts and statuses shown in the green and gold interface.

Our Project Manager is **Cruzin, Renz Andrei**, with members **Bagaindoc III, Antonio; Estrella, Michael Angelo; Montes, Dessy Rose; and Suliguin, Klark Kent**. See [our team record](TEAM.md) for our group roster.

## Start and stop the application

1. Install Python 3.11 or later if it is not already available.
2. Open a terminal in the extracted `TAMaral` folder.
3. Run `python app.py` or double-click `start.bat` on Windows.
4. Open [http://127.0.0.1:8765](http://127.0.0.1:8765) in a modern browser.
5. Leave the terminal open while using TAMaral. Press `Ctrl+C` in that terminal to stop the server.

The first run uses fictitious demonstration records. Your changes persist in `data/tamaral.sqlite3`. No login or internet connection is needed. If port 8765 is busy, run `python app.py --port 8766` and open the matching address.

For a blank database without changing your existing workspace, run:

```bash
python app.py --empty --database data/my-group.sqlite3
```

## Find your way around

| View | Use it to |
| --- | --- |
| Mission Control | Inspect live totals, completion, pending work, and approaching deadlines. |
| Student Grove | Add students and maintain their profiles. |
| Quest Board | Define academic tasks, deadlines, priorities, and assigned students. |
| Submission Checkpoint | Record, revise, or reset a student's submission for an assigned task. |
| Tamaraw Trail | Inspect individual students' task progress. |

On a smaller screen, use the navigation control to move between views. The interface uses text labels as well as color to identify statuses. Dialogs support keyboard navigation and can be dismissed using their cancel control or `Escape`.

## Read Mission Control

Mission Control summarizes the records currently stored in the database. Student and task totals come from saved records. The assignment total is the number of student-task pairs, so assigning one task to three students creates three assignments.

Submitted work includes both on-time and late submissions. Pending work means all assignments without a recorded submission, including overdue work. Overdue is therefore a subset of pending, rather than an additional total to add to pending.

Completion is:

```text
submitted assigned tasks / all assigned tasks × 100
```

The result is rounded to one decimal place. A student with no assigned tasks has 0% completion. Use the dashboard's linked metrics or the navigation to inspect the records behind a count.

## Add a student

1. Open **Student Grove**.
2. Choose the add-student action.
3. Enter a student ID, full name, course, and section. Email is optional.
4. Save the form.
5. Confirm that the new student appears in the directory and the dashboard count updates.

Student IDs are normalized to uppercase and must be unique. Use 3 to 32 letters, digits, underscores, or hyphens, beginning with a letter or digit. Names require at least two characters. Required fields cannot contain only spaces. If validation fails, correct the message shown and save again.

Example fictitious profile:

| Field | Example |
| --- | --- |
| Student ID | TAM-2026-009 |
| Name | Alex Demo |
| Course | BS Information Technology |
| Section | TX21 |
| Email | alex.demo@example.com |

## Search, edit, and delete a student

Use the Student Grove search field to find a profile by name or student ID. Clear the search field to show the full directory again.

To edit, choose the student's edit action, change the profile fields, and save. The unique-ID rule still applies if you change the student ID.

To delete, choose the student's delete action and read the confirmation before proceeding. Deletion removes the student and their associated assignments and submission records. It does not remove other students or the academic tasks themselves. Cancel if you need to keep the student's history. Back up the database before deleting information you may need later.

## Create an academic task

1. Open **Quest Board**.
2. Choose the create-task action.
3. Enter a title and subject.
4. Set the deadline, priority, and optional description.
5. Select the students who should complete the task.
6. Save and confirm that the task appears with the correct assignment count.

The interface's date and time fields use **Asia/Manila time, UTC+08:00**, regardless of your computer's timezone. A task may have a past deadline, which is useful when entering historical records. A task without assigned students is allowed and has 0% completion.

## Edit task details and assignments

Open the task's edit action. You can revise the title, subject, description, priority, deadline, and assigned students.

Existing submissions stay attached to students who remain assigned. Removing a student from a task removes that assignment and its submission, if one exists. Reassigning the student later creates an unsubmitted assignment. Changing a deadline may change whether an existing submission is on time or late because status is calculated against the current task deadline.

Deleting a task removes its assignments and associated submissions after confirmation. Student profiles remain available.

## Record a submission

1. Open **Submission Checkpoint**.
2. Find the student's assignment. Use the search and status controls to narrow the list.
3. Choose the record or update action for that assignment.
4. Enter the actual submission date and time and an optional note.
5. Save and confirm the new status.
6. Check Mission Control or Tamaraw Trail to see the updated progress.

Only an existing assignment can receive a submission. If the student or task is missing, create it first; then assign the student through the task form. Future submission timestamps are rejected. Record the time the work was actually submitted.

A submission contains a timestamp and note. TAMaral does not store uploaded coursework files.

## Understand submission status

| Status | Meaning |
| --- | --- |
| Pending | No submission is recorded, and the deadline has not passed. |
| Overdue | No submission is recorded, and the current time is after the deadline. |
| On time | A submission is recorded at or before the deadline. The API status key is `submitted`. |
| Late | A submission is recorded after the deadline. |

A timestamp exactly equal to the deadline is on time. An unsubmitted assignment at the exact deadline is still pending; it becomes overdue after that instant. Both submitted and late work count toward completion.

To correct a time or note, reopen the assignment's submission action and save the corrected values. To remove a recorded submission, use its reset action and confirm if prompted. Resetting preserves the assignment but removes the submission timestamp; its status becomes pending or overdue according to the deadline.

## Follow Tamaraw Trail

Open **Tamaraw Trail** to inspect progress by student. Each trail uses the same assignments and submission data as the dashboard, so recording or resetting a submission changes the trail after the application refreshes its data.

Read the completion value alongside the number of submitted and assigned tasks. Late work is completed work, but its status remains visible so the completion percentage does not hide lateness.

## Preserve and transfer your data

1. Stop the server using `Ctrl+C`.
2. Copy `data/tamaral.sqlite3` to a safe location.
3. Restart the app when the copy is complete.

To use a copied database, start TAMaral with `python app.py --database path/to/copied.sqlite3`. Do not copy over a database while TAMaral is writing to it. Keep your source package and database backup separately; the database is excluded from version control.

## Troubleshooting

| Problem | What to do |
| --- | --- |
| `python` is not recognized | Install Python and enable its PATH option, or try the platform's `python3` command. |
| Address already in use | Stop the other TAMaral server or choose a different `--port`. |
| Browser cannot connect | Confirm the server is still running and the address and port match its startup message. |
| Save fails with a validation message | Correct required fields, duplicate IDs, invalid dates, or future submission timestamps, then retry. |
| A student is unavailable for submission | Edit the task and assign that student first. |
| Records appear missing | Confirm you started with the intended `--database` path and clear search or status filters. |
| Browser shows a request error | Keep the server open, use the retry action, and reload the page if needed. |
| Progress looks unexpected | Check assignments, submitted timestamps, and the task's current deadline. Pending includes overdue. |

## Classroom demonstration

Use fictitious data, rehearse the [demonstration script](DEMO_SCRIPT.md), and keep the actual [test report](../evidence/TEST_REPORT.md) available. Each of the five members should explain their real contribution and the workflows they tested.
