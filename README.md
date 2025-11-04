# Task Loop

Real-time collaborative document editing web application with authentication, version control, persistence, and lightweight conflict visualization.

## Features
| Feature | Description |
|---------|-------------|
| Real-time Collaboration | Changes propagate instantly via Flask-SocketIO |
| Concurrency | Last Write Wins strategy (whole document replace) |
| Presence | Live user count broadcast to all clients |
| Debounce | 400ms client-side batching of edits |
| Version History | Last 10 edits with line-based summaries |
| Persistence | JSON file `data/document.json` auto-created and updated |
| Conflict Visualization | Highlights rapid multi-user edits on same line |
| Authentication | Flask-Login local user store (hashed passwords) |

## Getting Started

### 1. Local Environment
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run_server.py
```
Visit: http://localhost:5000

### 2. PowerShell Convenience
```powershell
python -m venv .venv
. .venv\Scripts\Activate.ps1
pip install -r requirements.txt
./run_server.ps1
```

### 3. Tests
```bash
pytest -q
```
PowerShell:
```powershell
./run_test.ps1
```

### 4. Docker
```bash
docker build -t taskloop .
docker run -p 5000:5000 taskloop
```

## Data Format (`data/document.json`)
```json
{
	"content": "Current full text",
	"history": [
		{"user": "alice", "timestamp": "2025-11-04T12:00:00Z", "summary": "Line 3 updated"}
	]
}
```

## Conflict Event Payload
```json
{
	"conflicts": [
		{"line": 2, "previous_user": "alice", "current_user": "bob"}
	]
}
```

## Version Summaries
Summaries list changed line numbers; single line example: `Line 5 updated`.

## Security Notes
| Aspect | Detail |
|--------|--------|
| Passwords | Hashed with Werkzeug |
| Secret Key | Replace `SECRET_KEY` before production |
| Transport | Consider HTTPS + proxy for production |

## Roadmap Ideas
| Area | Enhancement |
|------|------------|
| Collaboration | CRDT/OT per-character operations |
| UX | Cursor positions & user color tags |
| Access | Roles & document sharing |
| Storage | Database backend (SQLite/PostgreSQL) |

## License
Open source (add specific license if desired).