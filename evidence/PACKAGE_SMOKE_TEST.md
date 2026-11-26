# QUINTAMS TAMaral fresh package verification

Executed: 2026-11-26T00:22:15.346341+00:00 UTC.

The current deliverable files were zipped, CRC-checked, extracted to a new workspace folder, and started as a separate Python process on an available localhost port. The normal demonstration database was not used.

| Check | Actual outcome |
| --- | --- |
| Freshly extracted source starts through app.py with no third-party Python packages. | Passed |
| The --empty option produces an empty persistent workspace. | Passed |
| The served application identifies QUINTAMS in its actual HTML. | Passed |
| Student creation, task assignment, late submission, and 100% completion work through live HTTP. | Passed |
| After stopping and restarting the extracted app, all records, notes, and progress persist. | Passed |

The extracted app was stopped, restarted with the same new SQLite database, and checked over HTTP. Both processes were stopped after verification. The test used fictional records only.

Reproduce by extracting the source package, starting `python app.py --empty --database data/package-check.sqlite3`, creating a student/task/submission, stopping with Ctrl+C, and restarting with the same database path.
