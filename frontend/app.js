"use strict";

const $ = (selector) => document.querySelector(selector);
const studentForm = $("#student-form");
let editingId = null;

// ---------- API integration ----------
async function api(path, { method = "GET", body } = {}) {
  const headers = {};
  const token = sessionStorage.getItem("token");
  if (token) headers.Authorization = `Bearer ${token}`;
  if (body) headers["Content-Type"] = "application/json";

  let response;
  try {
    response = await fetch(`/api${path}`, { method, headers, body: body && JSON.stringify(body) });
  } catch {
    throw { message: "Cannot reach the server. Is it running?", details: [] };
  }
  if (response.status === 204) return null;
  const data = await response.json();
  if (!response.ok) {
    if (response.status === 401 && path !== "/auth/login") showLogin();
    throw data.error;
  }
  return data;
}

// ---------- Views ----------
function isAdmin() { return sessionStorage.getItem("role") === "admin"; }

function showLogin() {
  sessionStorage.clear();
  document.querySelectorAll("dialog[open]").forEach((dialog) => dialog.close());
  $("#login-view").hidden = false;
  $("#students-view").hidden = true;
  $("#session").hidden = true;
}

async function showStudents() {
  $("#login-view").hidden = true;
  $("#students-view").hidden = false;
  $("#session").hidden = false;
  $("#who").textContent = `Signed in as ${sessionStorage.getItem("role")}`;
  $("#add").hidden = !isAdmin();
  const courses = await api("/courses");
  studentForm.course.replaceChildren(new Option("Select a course", ""), ...courses.map((c) => new Option(c)));
  await loadStudents();
}

let latestLoad = 0;
async function loadStudents() {
  const thisLoad = ++latestLoad;
  const term = $("#search").value.trim();
  const students = await api(term ? `/students?search=${encodeURIComponent(term)}` : "/students");
  if (thisLoad !== latestLoad) return; // a newer search has replaced this one
  $("#count").textContent = students.length ? `${students.length} student(s)` : "No students found";
  $("#rows").replaceChildren(...students.map(buildRow));
}

// textContent (never innerHTML) keeps user data from being run as HTML.
function buildRow(student) {
  const row = document.createElement("tr");
  for (const key of ["student_id", "name", "email", "phone", "course", "registration_date"]) {
    row.insertCell().textContent = student[key];
  }
  const actions = row.insertCell();
  actions.className = "row-actions";
  actions.append(button("View", "secondary", () => viewStudent(student.student_id)));
  if (isAdmin()) {
    actions.append(
      button("Edit", "secondary", () => openForm(student.student_id)),
      button("Delete", "danger", () => deleteStudent(student)),
    );
  }
  return row;
}

function button(label, style, onClick) {
  const element = document.createElement("button");
  element.textContent = label;
  element.className = style;
  element.addEventListener("click", () => onClick().catch(showError));
  return element;
}

let toastTimer;
function toast(message, isError = false) {
  const element = $("#toast");
  element.textContent = message;
  element.className = `show${isError ? " error" : ""}`;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { element.className = ""; }, 3000);
}
const showError = (error) => toast(error.message || "Something went wrong", true);

// ---------- Student actions ----------
async function viewStudent(id) {
  const student = await api(`/students/${id}`);
  const labels = { student_id: "Student ID", name: "Name", email: "Email", phone: "Phone",
                   course: "Course", registration_date: "Registration date" };
  $("#details").replaceChildren(...Object.entries(labels).flatMap(([key, label]) => {
    const term = document.createElement("dt");
    const value = document.createElement("dd");
    term.textContent = label;
    value.textContent = student[key];
    return [term, value];
  }));
  $("#detail-dialog").showModal();
}

function clearFormErrors() {
  studentForm.querySelectorAll("[data-error]").forEach((e) => { e.textContent = ""; });
  studentForm.querySelectorAll(".invalid").forEach((e) => e.classList.remove("invalid"));
  $("#student-error").textContent = "";
}

async function openForm(id = null) {
  const student = id ? await api(`/students/${id}`) : null;
  editingId = id;
  studentForm.reset();
  clearFormErrors();
  $("#form-title").textContent = id ? `Edit student #${id}` : "Add student";
  if (student) {
    for (const key of ["name", "email", "phone", "course", "registration_date"]) {
      studentForm[key].value = student[key];
    }
  }
  $("#form-dialog").showModal();
}

async function deleteStudent(student) {
  if (!confirm(`Delete ${student.name} (ID ${student.student_id})? This cannot be undone.`)) return;
  await api(`/students/${student.student_id}`, { method: "DELETE" });
  toast("Student deleted");
  await loadStudents();
}

// ---------- Events ----------
studentForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearFormErrors();
  const body = Object.fromEntries(new FormData(studentForm));
  if (!body.registration_date) delete body.registration_date;
  const save = studentForm.querySelector("[type=submit]");
  save.disabled = true;
  try {
    await api(editingId ? `/students/${editingId}` : "/students",
              { method: editingId ? "PUT" : "POST", body });
    $("#form-dialog").close();
    toast(editingId ? "Student updated" : "Student added");
    await loadStudents();
  } catch (error) {
    $("#student-error").textContent = error.message;
    for (const { field, message } of error.details || []) {
      const slot = studentForm.querySelector(`[data-error="${field}"]`);
      if (slot) {
        slot.textContent = message;
        studentForm[field].classList.add("invalid");
      }
    }
  } finally {
    save.disabled = false;
  }
});

$("#login-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  $("#login-error").textContent = "";
  try {
    const result = await api("/auth/login", { method: "POST", body: Object.fromEntries(new FormData(event.target)) });
    sessionStorage.setItem("token", result.access_token);
    sessionStorage.setItem("role", result.role);
    event.target.reset();
    await showStudents();
  } catch (error) {
    $("#login-error").textContent = error.message;
  }
});

let searchTimer;
$("#search").addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => loadStudents().catch(showError), 250);
});
$("#add").addEventListener("click", () => openForm().catch(showError));
$("#logout").addEventListener("click", showLogin);
document.querySelectorAll("[data-close]").forEach((b) =>
  b.addEventListener("click", () => b.closest("dialog").close()));

if (sessionStorage.getItem("token")) showStudents().catch(showError);
else showLogin();
