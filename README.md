# Student Management System

Task 4: Understanding Frontend, Middleware, Backend and Database Architecture.

A small full-stack application to add, view, update, delete and search student records.

![Student list](docs/images/students.png)

## Technology stack

| Layer             | Technology                   |
| ----------------- | ---------------------------- |
| Frontend          | HTML, CSS, JavaScript        |
| Middleware        | FastAPI middleware           |
| Backend           | Python, FastAPI              |
| Database          | SQLite                       |
| API testing       | Postman collection, pytest   |
| API documentation | Swagger (built into FastAPI) |

## Run it

Needs Python 3.10 or newer. Run these from the project folder.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn backend.app.main:app --reload
```

- Application: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/docs (needs internet to load its page assets)

The database file `database/student_management.db` is created on first run with three sample students.

### Demo logins

| Username | Password  | Can do               |
| -------- | --------- | -------------------- |
| admin    | admin123  | Everything           |
| viewer   | viewer123 | View and search only |

These are for local learning. To change them, set `ADMIN_PASSWORD` / `VIEWER_PASSWORD` before the database is first created. Set `SECRET_KEY` to keep logins valid across restarts.

### Using Swagger

Call `POST /api/auth/login`, copy `access_token`, click **Authorize** and paste it.

## Test it

```bash
pytest                              # also rewrites the reports
```

**Postman:** import `postman/collection.json` and use _Run collection_ while the server is running. Command line: `npx newman run postman/collection.json`.

## Documentation

1. [Concepts: WHAT, WHY, HOW, WHEN](docs/01_concepts.md)
2. [Architecture diagrams and API reference](docs/02_architecture.md)
3. [Database schema and ER diagram](docs/03_database.md)
4. [Database testing report](reports/database_testing_report.md)
5. [API testing report](reports/api_testing_report.md) and [Postman run output](reports/newman_report.txt)

## Project structure

```
backend/app/
  main.py         API endpoints
  middleware.py   authentication, authorization, logging, headers
  errors.py       error handling
  schemas.py      input validation
  services.py     business logic
  repository.py   SQL queries
  database.py     connection and setup
  security.py     passwords and tokens
  config.py       settings
frontend/         index.html, styles.css, app.js
database/         schema.sql, seed.sql, queries.sql
tests/            database and API tests
postman/          Postman collection
docs/, reports/   documentation and test reports
```
