"""API tests: the full path frontend request -> middleware -> backend -> database."""
import pytest

from backend.app.security import create_token

NEHA = {"name": "Neha Verma", "email": "neha@example.com", "phone": "9876500010",
        "course": "BCA", "registration_date": "2026-12-01"}


def add(client, headers, **changes):
    return client.post("/api/students", json={**NEHA, **changes}, headers=headers)


def test_crud_and_search(client, admin, record):
    created = add(client, admin)
    sid = created.json()["student_id"]
    record("api", "API-01", "Add a student", 201, created.status_code)
    record("api", "API-02", "View all students", 1, len(client.get("/api/students", headers=admin).json()))
    one = client.get(f"/api/students/{sid}", headers=admin)
    record("api", "API-03", "View one student", "Neha Verma", one.json()["name"])
    updated = client.put(f"/api/students/{sid}", json={**NEHA, "course": "MCA"}, headers=admin)
    record("api", "API-04", "Update a student", "200 MCA", f"{updated.status_code} {updated.json()['course']}")

    search = lambda term: len(client.get("/api/students", params={"search": term}, headers=admin).json())
    record("api", "API-05", "Search by partial name, any case", 1, search("nEh"))
    record("api", "API-06", "Search by ID", 1, search(str(sid)))
    record("api", "API-07", "Search with no match", 0, search("zzz"))
    record("api", "API-08", "Search for % is treated as text", 0, search("%"))
    record("api", "API-09", "SQL injection text in search", 0, search("' OR '1'='1"))

    deleted = client.delete(f"/api/students/{sid}", headers=admin)
    record("api", "API-10", "Delete a student", 204, deleted.status_code)
    record("api", "API-11", "View a deleted student", 404,
           client.get(f"/api/students/{sid}", headers=admin).status_code)
    record("api", "API-12", "Delete a student twice", 404,
           client.delete(f"/api/students/{sid}", headers=admin).status_code)
    record("api", "API-13", "Update a missing student", 404,
           client.put("/api/students/999", json=NEHA, headers=admin).status_code)


def test_duplicates(client, admin, record):
    add(client, admin)
    record("api", "API-14", "Add duplicate email", 409, add(client, admin).status_code)
    record("api", "API-15", "Duplicate email, different case", 409,
           add(client, admin, email="NEHA@example.com").status_code)
    other = add(client, admin, email="other@example.com").json()
    clash = client.put(f"/api/students/{other['student_id']}", json=NEHA, headers=admin)
    record("api", "API-16", "Update to another student's email", 409, clash.status_code)


INVALID = [
    ("API-17", "Blank name", {"name": "  "}),
    ("API-18", "Name with digits", {"name": "Neha123"}),
    ("API-19", "Invalid email", {"email": "neha.example.com"}),
    ("API-20", "Phone with letters", {"phone": "98765abcde"}),
    ("API-21", "Unknown course", {"course": "Astrology"}),
    ("API-22", "Impossible date", {"registration_date": "2026-02-30"}),
    ("API-23", "Future date", {"registration_date": "2999-01-01"}),
    ("API-24", "Unexpected extra field", {"role": "admin"}),
]


@pytest.mark.parametrize("case_id, scenario, change", INVALID, ids=[c[0] for c in INVALID])
def test_invalid_input(client, admin, record, case_id, scenario, change):
    record("api", case_id, scenario, 422, add(client, admin, **change).status_code)


def test_missing_fields_and_bad_requests(client, admin, record):
    response = client.post("/api/students", json={}, headers=admin)
    fields = ",".join(sorted(d["field"] for d in response.json()["error"]["details"]))
    record("api", "API-25", "Missing all required fields", "course,email,name,phone", fields)
    broken = client.post("/api/students", content="{bad",
                         headers={**admin, "Content-Type": "application/json"})
    record("api", "API-26", "Malformed JSON", 422, broken.status_code)
    record("api", "API-27", "Non-numeric ID", 422,
           client.get("/api/students/abc", headers=admin).status_code)
    record("api", "API-28", "Very large ID", 422,
           client.get(f"/api/students/{10**30}", headers=admin).status_code)


def test_unicode_and_formatting(client, admin, record):
    response = add(client, admin, name="प्रिया  शर्मा", phone="+91 98765-00010")
    body = response.json()
    record("api", "API-29", "Hindi name accepted, spaces tidied", "प्रिया शर्मा", body["name"])
    record("api", "API-30", "Phone separators removed", "+919876500010", body["phone"])


def test_security(client, admin, viewer, record):
    record("api", "API-31", "No token", 401, client.get("/api/students").status_code)
    forged = {"Authorization": "Bearer abc.def"}
    record("api", "API-32", "Forged token", 401, client.get("/api/students", headers=forged).status_code)
    expired = {"Authorization": f"Bearer {create_token('admin', 'admin', ttl=-1)}"}
    record("api", "API-33", "Expired token", 401, client.get("/api/students", headers=expired).status_code)
    wrong = client.post("/api/auth/login", json={"username": "admin", "password": "nope"})
    record("api", "API-34", "Wrong password", 401, wrong.status_code)
    record("api", "API-35", "Viewer can read", 200, client.get("/api/students", headers=viewer).status_code)
    record("api", "API-36", "Viewer cannot add", 403, add(client, viewer).status_code)
    record("api", "API-37", "Viewer cannot delete", 403,
           client.delete("/api/students/1", headers=viewer).status_code)
    health = client.get("/api/health")
    record("api", "API-38", "Middleware adds a request ID", True, "X-Request-ID" in health.headers)
    record("api", "API-39", "Swagger UI available", 200, client.get("/docs").status_code)
    record("api", "API-40", "Frontend served", 200, client.get("/").status_code)
