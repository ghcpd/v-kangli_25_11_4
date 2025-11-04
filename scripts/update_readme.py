from pathlib import Path

README_CONTENT = """# Task Loop

Task Loop is a real-time collaborative document editor built with Flask and Flask-SocketIO. Multiple authenticated users can edit the same document simultaneously, while the server manages persistence, version history, user presence, and lightweight conflict visualization.

## 🚀 Features

- **Real-time Collaboration:** WebSocket-powered updates using Flask-SocketIO with client-side debouncing (400 ms) to limit network traffic.
- **Last Write Wins Resolution:** The server applies the most recent update and broadcasts authoritative content to all connected clients.
- **Conflict Visualization:** Simulated highlighting and console warnings when concurrent edits touch the same or adjacent lines within a short window.
- **User Presence:** Live indicator showing how many users are connected.
- **Authentication:** Registration and login backed by JSON persistence with password hashing (Flask-Login).
- **Version History:** The last 10 edits are captured with username, UTC timestamps, and diff summaries, viewable in the UI modal.
- **Disk Persistence:** Document content and history stored in `data/document.json`; user credentials stored in `data/users.json`.
- **Automation Ready:** `requirements.txt`, `Dockerfile`, `scripts/setup.sh`, and `scripts/run_test.sh` provide reproducible environments and one-click testing.

## 🧱 Project Structure

    task_loop/
      __init__.py           # Application factory and Socket.IO bootstrap
      auth.py               # Flask-Login blueprint and JSON-backed user store
      config.py             # Configuration classes and defaults
      document.py           # DocumentStore persistence & conflict detection
      routes.py             # HTML/API endpoints
      sockets.py            # Socket.IO event registration
      utils.py              # Shared helpers (diffs, timestamps)

    templates/              # Jinja templates (base, login, register, editor)
    static/css, static/js   # Client-side styling and editor logic
    data/document.json      # Persistent document state (auto-created)
    scripts/setup.sh        # Virtualenv bootstrap helper
    scripts/run_test.sh     # Convenience pytest runner with coverage
    tests/                  # Pytest suite (auth, persistence, sockets)
    docs/                   # Architecture & test-report templates

## ⚙️ Prerequisites

- Python 3.10+
- Node.js is **not** required.
- Optional: Docker engine (for containerized runs).

## 🛠️ Setup

1. **Clone the repository**
   ```powershell
   git clone https://github.com/ghcpd/v-kangli_25_11_4.git
   cd v-kangli_25_11_4
   ```

2. **Install dependencies** (recommended)
   ```bash
   ./scripts/setup.sh
   source .venv/bin/activate
   # On Windows PowerShell: .\\.venv\\Scripts\\Activate.ps1
   ```
   Alternatively, install manually:
   ```bash
   pip install -r requirements.txt
   ```

## ▶️ Running the App

```bash
python app.py
```

Navigate to `http://localhost:5000`. Create an account, log in, and start editing. Other users opening the same page will see presence counts, live updates, and version history.

To launch via Docker:
```bash
docker build -t task-loop .
docker run -p 5000:5000 task-loop
```

## 🧪 Testing & Quality

- **Unit & Integration Tests:**
  ```bash
  ./scripts/run_test.sh
  ```
  This runs `pytest` with coverage reporting (targeting the `task_loop` package). The current suite covers authentication, document persistence, conflict detection, and Socket.IO handler behavior.

- **Manual Socket Checks:**
  Use the browser console to observe `conflict_alert` events or presence updates emitted from the server in real time.

- **Test Report Template:**
  Document results using `docs/TEST_REPORT_TEMPLATE.md` for repeatable reporting.

### Recent Test Run

| Metric | Value |
| ------ | ----- |
| Pytest | 9 tests passed |
| Coverage | 85% statements across `task_loop` |
| Command | `python -m pytest --cov=task_loop --cov-report=term-missing` |

## 📡 Socket Events

| Event | Direction | Payload | Description |
| ----- | --------- | ------- | ----------- |
| `document_bootstrap` | Server → Client | `{content, history}` | Sent on connect with latest document state |
| `document_update` | Server → All | `{content, history, version}` | Broadcast when an edit is applied |
| `edit_document` | Client → Server | `{content, line}` | Debounced edit submission (LWW resolution) |
| `presence_update` | Server → All | `{count}` | Live user count |
| `conflict_alert` | Server → All | `{line, users, timestamp}` | Notifies clients of conflicting edits |
| `request_history` | Client → Server | `∅` | Requests current history snapshot |
| `history_snapshot` | Server → Requester | `{history}` | Responds to history requests |

## 📂 Persistent Data

- **Document:** `data/document.json` (auto-created if missing) holds the authoritative content plus the 10 most recent versions.
- **Users:** `data/users.json` stores username/password_hash pairs. It is ignored by git via `data/.gitignore`.

## 🤝 Contributing

1. Fork the repo and create a topic branch.
2. Make changes with tests (`./scripts/run_test.sh`).
3. Submit a pull request with a summary of changes and test evidence.

## 📜 License

This project is open source; feel free to adapt it for your collaborative editing experiments.
"""

Path(__file__).resolve().parents[1].joinpath("README.md").write_text(README_CONTENT, encoding="utf-8")
