# API Testing Report

- Generated: 2026-12-23 by `pytest` (do not edit by hand)
- Environment: Python 3.15.3, SQLite 3.53.4
- Result: **40 of 40 cases passed**

| ID | Scenario | Expected | Actual | Status |
|---|---|---|---|---|
| API-01 | Add a student | 201 | 201 | PASS |
| API-02 | View all students | 1 | 1 | PASS |
| API-03 | View one student | Neha Verma | Neha Verma | PASS |
| API-04 | Update a student | 200 MCA | 200 MCA | PASS |
| API-05 | Search by partial name, any case | 1 | 1 | PASS |
| API-06 | Search by ID | 1 | 1 | PASS |
| API-07 | Search with no match | 0 | 0 | PASS |
| API-08 | Search for % is treated as text | 0 | 0 | PASS |
| API-09 | SQL injection text in search | 0 | 0 | PASS |
| API-10 | Delete a student | 204 | 204 | PASS |
| API-11 | View a deleted student | 404 | 404 | PASS |
| API-12 | Delete a student twice | 404 | 404 | PASS |
| API-13 | Update a missing student | 404 | 404 | PASS |
| API-14 | Add duplicate email | 409 | 409 | PASS |
| API-15 | Duplicate email, different case | 409 | 409 | PASS |
| API-16 | Update to another student's email | 409 | 409 | PASS |
| API-17 | Blank name | 422 | 422 | PASS |
| API-18 | Name with digits | 422 | 422 | PASS |
| API-19 | Invalid email | 422 | 422 | PASS |
| API-20 | Phone with letters | 422 | 422 | PASS |
| API-21 | Unknown course | 422 | 422 | PASS |
| API-22 | Impossible date | 422 | 422 | PASS |
| API-23 | Future date | 422 | 422 | PASS |
| API-24 | Unexpected extra field | 422 | 422 | PASS |
| API-25 | Missing all required fields | course,email,name,phone | course,email,name,phone | PASS |
| API-26 | Malformed JSON | 422 | 422 | PASS |
| API-27 | Non-numeric ID | 422 | 422 | PASS |
| API-28 | Very large ID | 422 | 422 | PASS |
| API-29 | Hindi name accepted, spaces tidied | प्रिया शर्मा | प्रिया शर्मा | PASS |
| API-30 | Phone separators removed | +919876500010 | +919876500010 | PASS |
| API-31 | No token | 401 | 401 | PASS |
| API-32 | Forged token | 401 | 401 | PASS |
| API-33 | Expired token | 401 | 401 | PASS |
| API-34 | Wrong password | 401 | 401 | PASS |
| API-35 | Viewer can read | 200 | 200 | PASS |
| API-36 | Viewer cannot add | 403 | 403 | PASS |
| API-37 | Viewer cannot delete | 403 | 403 | PASS |
| API-38 | Middleware adds a request ID | True | True | PASS |
| API-39 | Swagger UI available | 200 | 200 | PASS |
| API-40 | Frontend served | 200 | 200 | PASS |
