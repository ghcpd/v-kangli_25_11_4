# Task Loop Architecture Overview

## Project Goals
Task Loop is a Flask-based real-time collaborative editor featuring:
- Real-time synchronization over WebSockets using Flask-SocketIO.
- Last Write Wins conflict resolution with supplemental conflict visualization.
- Persistent JSON-backed storage for document content and version history.
- Lightweight authentication and presence tracking.

## High-Level Structure
```
task_loop/
    __init__.py           # Flask application factory and SocketIO initialization
    config.py             # Configuration classes and settings
    auth.py               # Authentication blueprint using Flask-Login
    document.py           # Document state management, persistence, and history logic
    sockets.py            # SocketIO event handlers (edit, presence, conflict detection)
    utils.py              # Shared helpers (diff generation, timestamps)

app.py                    # Entry point to run the application
wsgi.py                   # Production entry point (for Gunicorn, etc.)

templates/
    base.html             # Global layout, nav, script includes
    login.html            # Login form
    register.html         # Registration form
    editor.html           # Main collaborative editor interface
    history.html          # Partial template for history modal content

static/
    css/styles.css        # UI styling, conflict highlighting
    js/editor.js          # Client-side SocketIO logic, debounce, presence updates

static/img/               # (Optional) space for icons/assets

data/
    document.json         # Persistent document content + version history
    users.json            # Local user credential storage (hashed passwords)

scripts/
    run_test.sh           # Single command test runner
    setup.sh              # Environment bootstrap helper

requirements.txt         # Python dependencies
Dockerfile               # Container build definition
tests/
    conftest.py
    test_auth.py
    test_document.py
    test_conflicts.py
    test_version_history.py
README.md                # Project overview, setup, usage, and testing instructions
```

## Data Flow Summary
1. **Authentication**: Users register/login via standard Flask routes. Credentials persist in `data/users.json` with salted password hashes via Werkzeug security helpers.
2. **Document Lifecycle**: At startup, the application loads `data/document.json`. If missing, defaults are initialized. Each edit updates the in-memory document, appends a version entry (limited to the last 10), and writes back to disk.
3. **Real-time Updates**: Clients emit `edit_document` events after a 400 ms debounce. The server validates the session, applies Last Write Wins logic, logs versions, and broadcasts `document_update` to all clients.
4. **Presence Tracking**: Socket connections increment or decrement an in-memory counter; updates broadcast via `presence_update` events.
5. **Conflict Visualization**: When edits share the same line index within a configurable window, `conflict_alert` events broadcast with metadata for client highlighting.
6. **Version History UI**: Version entries are exposed through a REST endpoint and rendered in the editor via a modal and client-side fetch.

## Testing Strategy
- **Unit Tests**: Validate persistence helpers, authentication flows, and conflict detection heuristics.
- **Socket Tests**: Exercise SocketIO events using the Flask-SocketIO test client.
- **Integration Tests**: Simulate end-to-end edit scenarios ensuring history trimming, persistence writes, and presence updates.
- **Automation**: `pytest` orchestrates the suite, while `run_test.sh` standardizes execution, producing a JSON or JUnit-style report template for external consumption.

This blueprint guides the upcoming implementation steps.
