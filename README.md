# Task Loop

Task Loop is a real-time collaborative document editor built with Flask, Flask-SocketIO, and Flask-Login. Multiple authenticated users can edit the same document simultaneously, view live presence counts, and review a lightweight version history with conflict visualization.

## ✨ Features

- **Real-time collaboration** powered by WebSockets with Last Write Wins reconciliation.
- **User presence tracking** that displays connected collaborators.
- **Client-side debounce** (400 ms) to reduce network chatter while typing.
- **Persistent storage** of document content, user accounts, and last 10 versions in `data/document.json`.
- **Version history** showing username, UTC timestamp, and a diff summary for each edit.
- **Conflict detection** that highlights recently contested lines and surfaces console warnings on the client.
- **Authentication** via Flask-Login with local password hashing.

## 🚀 Getting Started

### 1. Set up the environment

```bash
./setup.sh
# or on Windows PowerShell
pwsh ./setup.sh
```

> The script creates `.venv`, upgrades `pip`, and installs dependencies from `requirements.txt`.

### 2. Run the development server

```bash
# Activate the virtual environment first if not already active
source .venv/bin/activate              # macOS/Linux
.\.venv\Scripts\Activate.ps1          # Windows PowerShell

python app.py
```

The app listens on `http://localhost:5000`. Register a new account, log in, and start collaborating.

### 3. Run the automated test suite

```bash
./scripts/run_tests.sh                 # macOS/Linux
pwsh ./scripts/run_tests.ps1           # Windows PowerShell
```

Both scripts execute `pytest` with sensible defaults. See `test_report_template.md` for documenting test runs.

## 🧪 Tests

The `tests/` folder contains coverage for:

- Document persistence, versioning, and diff summaries.
- Conflict detection heuristics.
- Registration, login, and Socket.IO document updates.

Run tests manually with:

```bash
python -m pytest
```

## 🐳 Docker

A minimal Dockerfile is included for reproducible containers:

```bash
docker build -t task-loop .
docker run -p 5000:5000 task-loop
```

## 📂 Data Layout

- `data/document.json` stores the canonical document, last 10 versions, and registered users.
- The file is created on first launch if missing.

## 📝 Test Report Template

Use `test_report_template.md` to capture environment details, metrics, and follow-up actions after each run.

---

Happy collaborating!