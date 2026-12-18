# Task Management System

A full-stack task management API built with Flask, PostgreSQL, WebSockets, and a vanilla JS frontend.

<!-- Screenshot placeholder: save a screenshot of the UI as docs/screenshot.png, then replace this comment with:
![Task manager UI](docs/screenshot.png)
-->

---

## Features

- JWT-based user authentication (register, login, logout)
- Full task CRUD — add, update, delete, get all tasks
- Each task has title, description, priority, and status
- Analytics module using Pandas and NumPy
- Real-time task updates via WebSockets (Flask-SocketIO)
- Clean responsive frontend in HTML, CSS, and JavaScript
- PostgreSQL database with proper relational schema

---

## Tech Stack

| Layer       | Technology                        |
|-------------|-----------------------------------|
| Backend     | Python, Flask, Flask-SocketIO     |
| Auth        | Flask-JWT-Extended, Flask-Bcrypt  |
| Database    | PostgreSQL, Flask-SQLAlchemy      |
| Analytics   | Pandas, NumPy                     |
| Frontend    | HTML, CSS, Vanilla JavaScript     |
| Real-time   | WebSockets via Socket.IO          |

---

## Project Structure

```
Internship_Task_Manager/
├── app/
│   ├── __init__.py          # App factory, extension setup, static serving
│   ├── models.py            # User and Task SQLAlchemy models
│   ├── auth/
│   │   ├── __init__.py
│   │   └── routes.py        # /api/auth/register, /login, /me
│   ├── tasks/
│   │   ├── __init__.py
│   │   └── routes.py        # /api/tasks/ CRUD
│   ├── analytics/
│   │   ├── __init__.py
│   │   └── routes.py        # /api/analytics/
│   └── sockets/
│       ├── __init__.py
│       └── events.py        # WebSocket connect/disconnect handlers
├── frontend/
│   ├── index.html           # Single-page UI
│   ├── style.css            # Dark theme styling
│   └── app.js               # Fetch API + Socket.IO client logic
├── tests/                   # pytest suite (in-memory SQLite)
├── .github/workflows/       # CI: runs pytest on every push
├── .env.example             # Template for .env (copy, then fill in)
├── .gitignore
├── config.py                # Loads config from .env, no default secrets
├── run.py                   # Entry point
├── schema.sql               # Raw PostgreSQL schema
├── pytest.ini
├── requirements.txt
└── requirements-dev.txt     # requirements.txt + pytest
```

---

## Prerequisites

- Python 3.11+
- PostgreSQL 13+ installed and running
- Git

---

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/avadhi3103/Internship_Task_Manager.git
cd Internship_Task_Manager
```

### 2. Create and activate virtual environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Mac/Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up PostgreSQL database

Open pgAdmin or psql and run:

```sql
CREATE DATABASE task_manager;
CREATE USER task_user WITH PASSWORD 'yourpassword';
GRANT ALL PRIVILEGES ON DATABASE task_manager TO task_user;
```

Or run the provided schema file directly:

```bash
psql -U postgres -d task_manager -f schema.sql
```

### 5. Create the `.env` file

Copy the template and fill it in:

```bash
cp .env.example .env
```

`SECRET_KEY` and `JWT_SECRET_KEY` are required; the app refuses to start
without them. Generate each with
`python -c "import secrets; print(secrets.token_hex(32))"`, and replace
`your-password` in `DATABASE_URL` with your PostgreSQL password.

Optional settings:

- `FLASK_DEBUG=1` turns on debug mode for local development (off by default).
- `SOCKETIO_CORS_ORIGINS` is a comma-separated list of extra origins allowed
  to open a WebSocket. Leave it empty when the frontend is served by this app.

### 6. Run the application

```bash
python run.py
```

Server starts at `http://127.0.0.1:5000`

---

## API Reference

### Auth

| Method | Endpoint               | Description        | Auth Required |
|--------|------------------------|--------------------|---------------|
| POST   | /api/auth/register     | Register new user  | No            |
| POST   | /api/auth/login        | Login, get token   | No            |
| GET    | /api/auth/me           | Get current user   | Yes           |

### Tasks

| Method | Endpoint               | Description        | Auth Required |
|--------|------------------------|--------------------|---------------|
| GET    | /api/tasks/            | Get all tasks      | Yes           |
| POST   | /api/tasks/            | Create task        | Yes           |
| PATCH  | /api/tasks/<id>        | Update task        | Yes           |
| DELETE | /api/tasks/<id>        | Delete task        | Yes           |

`priority` must be `low`, `medium` or `high`; `status` must be `pending`,
`in_progress` or `completed`. Other values return 400. A `PATCH` only changes
the fields it sends, so `{"description": ""}` clears the description. Users can
only see and change their own tasks; anyone else's task returns 404.

### Analytics

| Method | Endpoint               | Description              | Auth Required |
|--------|------------------------|--------------------------|---------------|
| GET    | /api/analytics/        | Get task summary stats   | Yes           |

---

## Request Examples

### Register
```json
POST /api/auth/register
{
  "username": "avadhi",
  "email": "avadhi@example.com",
  "password": "Tr4ck-My-Tasks!"
}
```

### Login
```json
POST /api/auth/login
{
  "email": "avadhi@example.com",
  "password": "Tr4ck-My-Tasks!"
}
```

### Add Task (requires Authorization header)
```json
POST /api/tasks/
Headers: Authorization: Bearer <token>

{
  "title": "My Task",
  "description": "Task details here",
  "priority": "high",
  "status": "pending"
}
```

### Analytics Response
```json
GET /api/analytics/
{
  "total": 5,
  "completed": 2,
  "pending": 2,
  "in_progress": 1,
  "completion_percentage": 40.0,
  "priority_breakdown": {
    "high": 2,
    "medium": 2,
    "low": 1
  }
}
```

---

## WebSocket

Clients connect with their JWT token as auth:

```javascript
// Same origin as the page; set SOCKETIO_CORS_ORIGINS to allow other origins.
const socket = io({
  auth: { token: '<access_token>' }
});

socket.on('task_updated', (data) => { /* re-render tasks */ });
socket.on('task_deleted', (data) => { /* remove task from UI */ });
```

Events emitted by server on every task mutation — users only receive events for their own tasks.

---

## Running tests

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

The tests use an in-memory SQLite database, so PostgreSQL is not needed. They
cover registration, login, `/me`, task CRUD, input validation, cross-user
isolation (one user cannot read, edit or delete another's task) and the
analytics counts. GitHub Actions runs them on every push.

---

## Notes

- The `.env` file is excluded from version control via `.gitignore`
- Tokens expire after 15 minutes by default — re-login to get a fresh one
- `db.create_all()` runs on startup and creates tables automatically if they don't exist
- The frontend is served directly by Flask at `http://127.0.0.1:5000`
