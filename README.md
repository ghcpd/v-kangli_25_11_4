# Task Loop

Task Loop is a real-time collaborative document editor built with Flask, Flask-SocketIO, and Flask-Login. Multiple users can edit the same document concurrently, while the server keeps the canonical version, tracks the latest edits, and highlights potential conflicts.

## Features
- Real-time collaboration via WebSockets with a Last Write Wins strategy
- Presence indicator that updates dynamically as users connect or disconnect
- Client-side debounce (400 ms) that batches high-frequency edits
- Persistent storage of document content, version history, and user accounts in `data/document.json`
- Lightweight conflict detection and visualization when users edit the same line within a short interval
- Built-in user registration and login with password hashing
- Version history viewer with per-edit metadata (author, timestamp, summary)

## Getting Started

### Prerequisites
- Python 3.11+

### Local Setup
```bash
./setup.sh
```
On Windows PowerShell:
```powershell
.\run_tests.ps1  # installs pytest via setup.sh first
```

### Running the App
```bash
source venv/bin/activate  # or venv\Scripts\activate on Windows
python app.py
```
Then open <http://localhost:8000> in your browser. Register a new user, log in, and start editing.

### Running Tests
```bash
./run_tests.sh
```
Or on PowerShell:
```powershell
.
un_tests.ps1
```

### Docker
```bash
docker build -t task-loop .
docker run -p 8000:8000 task-loop
```

The container stores its document state in `/app/data/document.json`. Mount a volume if you need persistence beyond container lifetime.

## Project Layout
- `app.py` – Application entry point
- `task_loop/` – Flask blueprint, Socket.IO handlers, persistence helpers
- `data/document.json` – Persistent store (created automatically at first run)
- `tests/` – Pytest suite covering persistence and conflict detection logic
- `setup.sh`, `requirements.txt`, `Dockerfile` – Reproducible environments and runtime scripts

## Test Report Template
When executing tests, capture results in a table for easy analysis:

| Test Suite | Command | Result | Notes |
|-----------|---------|--------|-------|
| Unit | `pytest` | ☐ Pass ☐ Fail | |
| Integration | `pytest -k integration` | ☐ Pass ☐ Fail | |
| Lint | `flake8` | ☐ Pass ☐ Fail | |

Check the appropriate box after each run and record follow-up actions in the Notes column.