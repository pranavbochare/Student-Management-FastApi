# Frontend, Middleware, Backend and Database

A restaurant is a useful picture: the **frontend** is the menu and table, **middleware** is the doorman and the person who checks your order, the **backend** is the kitchen, and the **database** is the store room.

## WHAT are they?

| Component | Meaning | In this project |
|---|---|---|
| Frontend | The part the user sees and interacts with; runs in the browser | `frontend/` |
| Middleware | Code that runs between a request arriving and the endpoint handling it, and again on the response | `backend/app/middleware.py` |
| Backend | Server-side code that applies the application's rules and exposes APIs | `main.py`, `services.py` |
| Database | Organised, permanent storage of data | SQLite, `database/schema.sql` |

*"Middleware" also has a wider meaning: software that connects separate systems, such as message queues or API gateways.*

## WHY are they required?

- **Frontend:** people need a usable screen, not raw data or commands.
- **Middleware:** checks shared by many requests (login, permissions, logging, errors) are written once instead of in every endpoint.
- **Backend:** rules must run where users cannot change them. Anyone can edit JavaScript in their own browser.
- **Database:** data must survive restarts, stay consistent and be searchable.

Separating them lets each be changed, tested and scaled on its own. A mobile app could reuse this backend unchanged.

## HOW do they communicate?

| From → To | Protocol / method | Data format |
|---|---|---|
| Frontend → Middleware/Backend | HTTP(S) request (`fetch`) | JSON body, `Authorization` header |
| Middleware → Backend | Function call (`call_next`) | Python request object |
| Backend → Database | SQL through the `sqlite3` driver | Parameterised queries |
| Database → Backend | Result rows | Converted to Python dictionaries |
| Backend → Frontend | HTTP response | Status code and JSON |

| Method | Meaning | Success code |
|---|---|---|
| GET | Read | 200 |
| POST | Create | 201 |
| PUT | Replace/update | 200 |
| DELETE | Remove | 204 |

Error codes used: 401 not logged in, 403 not allowed, 404 not found, 409 conflict (duplicate), 422 invalid input, 500 server fault.

## WHEN and where is each used?

| Development stage | Main focus |
|---|---|
| 1. Requirements | Decide what data and actions are needed |
| 2. Design | Database schema and API contract first, then screens |
| 3. Build the database | Tables, keys, constraints |
| 4. Build the backend | Business rules and endpoints, tried in Swagger |
| 5. Add middleware | Authentication, validation, logging, error handling (early in real projects) |
| 6. Build the frontend | Screens that call the APIs |
| 7. Test and deploy | Database, API and browser tests |

At run time the frontend works when the user interacts, middleware on every request, the backend when an endpoint is matched, and the database when data is read or written. Not every application needs all four: a static portfolio site needs only a frontend.

## Key components

### Frontend
- **HTML** gives structure (`index.html`: login form, table, dialogs).
- **CSS** gives appearance and responsive layout (`styles.css`).
- **JavaScript** gives behaviour (`app.js`).
- **UI/UX:** UI is what it looks like; UX is how easy it is to use. Here: labelled fields, errors beside each field, delete confirmation, success messages, live search.
- **API integration:** the `api()` function in `app.js` sends every request, attaches the token and handles errors.

### Middleware
- **Authentication** (who are you?): a signed, expiring token is checked on each protected request.
- **Authorization** (what may you do?): `admin` can change records; `viewer` can only read.
- **Validation:** Pydantic models in `schemas.py` check types and formats. In FastAPI this runs at the endpoint boundary, after HTTP middleware.
- **Request handling:** request ID, timing log, security headers.
- **Error management:** one JSON error shape; internal details are logged, not sent to the client.

### Backend
- **Business logic** (`services.py`): course must exist, email must be unique, keep the old registration date on update.
- **API development** (`main.py`): REST endpoints, documented automatically in Swagger.
- **Server-side processing:** password hashing, token signing, search.

### Database
- **Storage and retrieval:** `INSERT`, `SELECT`, `UPDATE`, `DELETE`.
- **Relationships:** one course has many students (foreign key).
- **Management:** constraints, an index on name, transactions, parameterised queries.

## A second example: Library Management

| Layer | "Issue a book" |
|---|---|
| Frontend | Librarian picks a member and a book, clicks **Issue** |
| Middleware | Checks the librarian is logged in and the IDs are valid |
| Backend | Rules: is a copy available? Is the member under the borrowing limit? |
| Database | Adds a row to `loans` and reduces `available_copies`, in one transaction |
