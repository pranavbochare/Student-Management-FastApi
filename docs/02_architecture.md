# Application Architecture

## Architecture diagram

```mermaid
flowchart TD
    U([User]) --> F["Frontend<br/>HTML, CSS, JavaScript"]
    F -- "HTTP + JSON" --> M["Middleware<br/>request ID, logging, authentication,<br/>authorization, security headers"]
    M --> V["Validation<br/>Pydantic schemas"]
    V --> B["Backend<br/>FastAPI endpoints and business logic"]
    B --> R["Repository<br/>parameterised SQL"]
    R --> D[("Database<br/>SQLite: student_management")]
    D -- rows --> R
    R --> B
    B -- "status code + JSON" --> M
    M -- response --> F
    F -- "updated screen" --> U
```
![alt text](<Student Management API Architecture.png>)

## Request flow: adding a student

```mermaid
sequenceDiagram
    actor User
    participant FE as Frontend
    participant MW as Middleware
    participant BE as Backend
    participant DB as Database
    User->>FE: Fill form and click Save
    FE->>MW: POST /api/students (token, JSON)
    alt no valid token
        MW-->>FE: 401
    else not an admin
        MW-->>FE: 403
    else allowed
        MW->>BE: pass request on
        alt invalid input
            BE-->>FE: 422 with field messages
        else valid
            BE->>DB: INSERT
            alt email already exists
                DB-->>BE: UNIQUE constraint failed
                BE-->>FE: 409
            else saved
                DB-->>BE: new student_id
                BE-->>FE: 201 with the student
                FE-->>User: "Student added", table refreshes
            end
        end
    end
```

## API reference

Interactive Swagger documentation: `http://127.0.0.1:8000/docs`

| Method | Path | Purpose | Who |
|---|---|---|---|
| GET | `/api/health` | Is the server running? | anyone |
| POST | `/api/auth/login` | Get an access token | anyone |
| GET | `/api/courses` | List courses | admin, viewer |
| POST | `/api/students` | Add a student | admin |
| GET | `/api/students` | View all students | admin, viewer |
| GET | `/api/students?search=text` | Search by name or ID | admin, viewer |
| GET | `/api/students/{id}` | View one student | admin, viewer |
| PUT | `/api/students/{id}` | Update a student | admin |
| DELETE | `/api/students/{id}` | Delete a student | admin |

![Swagger UI](images/swagger.png)
