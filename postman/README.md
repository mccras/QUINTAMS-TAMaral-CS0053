# QUINTAMS API testing

The collection in this folder is the same Postman v2.1 collection that produced the packaged Newman results: **20 requests and 41 passing assertions**.

1. Start a separate test workspace with `python app.py --database data/api-demo.sqlite3`.
2. Import `TAMaral.postman_collection.json` into Postman.
3. Set the collection variable `baseUrl` to the running server, normally `http://127.0.0.1:8765`.
4. Run all requests in their saved order. The collection creates unique fictional records, checks student CRUD, assignment and submission rules, verifies the dashboard, and cleans up its records.
5. Review the actual runner results. Save Postman GUI screenshots if your instructor specifically requires that GUI format.

For the same command-line runner used in the recorded evidence, install Node.js and run:

```bash
npx --yes newman@6.2.3 run postman/TAMaral.postman_collection.json --reporters cli,json,junit --reporter-json-export evidence/newman.json --reporter-junit-export evidence/newman.xml
```

Run that command from the application's root folder. Newman is an optional development tool; TAMaral itself needs no Node.js or third-party Python packages.

Read `evidence/TEST_REPORT.md`, `evidence/API_TEST_REPORT.html`, and the raw JSON/XML/text outputs for the actual recorded execution. The collection uses historical timestamps in 2000 so deadline boundary checks remain deterministic and do not require future-dated submissions.
