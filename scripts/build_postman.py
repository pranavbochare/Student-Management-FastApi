"""Generates postman/collection.json (import it into Postman, or run it with newman)."""
import json
from pathlib import Path

STUDENT = {"name": "Postman Student", "email": "postman.{{run}}@example.com",
           "phone": "9876500042", "course": "BCA", "registration_date": "2026-12-01"}


def item(name, method, path, status, body=None, token="{{token}}", pre=None, extra=()):
    request = {"method": method, "url": "{{baseUrl}}" + path, "header": []}
    if token:
        request["header"].append({"key": "Authorization", "value": f"Bearer {token}"})
    if body is not None:
        request["header"].append({"key": "Content-Type", "value": "application/json"})
        request["body"] = {"mode": "raw", "raw": json.dumps(body, indent=2)}
    test = [f'pm.test("status is {status}", () => pm.response.to.have.status({status}));', *extra]
    events = [{"listen": "test", "script": {"exec": test}}]
    if pre:
        events.append({"listen": "prerequest", "script": {"exec": pre}})
    return {"name": name, "request": request, "event": events}


def login(name, user, variable):
    return item(name, "POST", "/api/auth/login", 200,
                {"username": user, "password": user + "123"}, token=None,
                extra=[f'pm.collectionVariables.set("{variable}", pm.response.json().access_token);'])


ONE = "/api/students/{{studentId}}"
items = [
    login("Login as admin", "admin", "token"),
    login("Login as viewer", "viewer", "viewerToken"),
    item("Add student", "POST", "/api/students", 201, STUDENT,
         pre=['pm.collectionVariables.set("run", Date.now());'],
         extra=['pm.collectionVariables.set("studentId", pm.response.json().student_id);']),
    item("View all students", "GET", "/api/students", 200),
    item("View one student", "GET", ONE, 200),
    item("Search by name", "GET", "/api/students?search=postman", 200),
    item("Search by ID", "GET", "/api/students?search={{studentId}}", 200),
    item("Update student", "PUT", ONE, 200, {**STUDENT, "course": "MCA"}),
    item("Duplicate email is refused", "POST", "/api/students", 409, STUDENT),
    item("Missing fields are refused", "POST", "/api/students", 422, {}),
    item("Invalid phone is refused", "POST", "/api/students", 422, {**STUDENT, "phone": "abc"}),
    item("No token is refused", "GET", "/api/students", 401, token=None),
    item("Viewer cannot delete", "DELETE", ONE, 403, token="{{viewerToken}}"),
    item("Delete student", "DELETE", ONE, 204),
    item("Deleted student is gone", "GET", ONE, 404),
]
collection = {
    "info": {"name": "Student Management System",
             "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"},
    "item": items,
    "variable": [{"key": "baseUrl", "value": "http://127.0.0.1:8000"}],
}
Path(__file__).resolve().parents[1].joinpath("postman", "collection.json").write_text(
    json.dumps(collection, indent=2) + "\n")
