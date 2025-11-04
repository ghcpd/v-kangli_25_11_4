"""In-memory coordination helpers for realtime collaboration."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
from threading import Lock
from typing import Any

from flask_socketio import SocketIO

from .storage import DocumentStore

CONFLICT_WINDOW_SECONDS = 5


class DocumentState:
    """Track runtime state including presence and conflict hints."""

    def __init__(self, store: DocumentStore) -> None:
        self.store = store
        self._sessions: set[str] = set()
        self._conflicts: dict[int, dict[str, Any]] = defaultdict(dict)
        self._lock = Lock()

    def register_session(self, sid: str) -> int:
        with self._lock:
            self._sessions.add(sid)
            return len(self._sessions)

    def remove_session(self, sid: str) -> int:
        with self._lock:
            self._sessions.discard(sid)
            return len(self._sessions)

    def detect_conflicts(self, username: str, changed_lines: list[int]) -> list[dict[str, Any]]:
        if not changed_lines:
            return []
        now = datetime.now(timezone.utc)
        conflicts: list[dict[str, Any]] = []
        with self._lock:
            for line in changed_lines:
                if line < 0:
                    continue
                record = self._conflicts.get(line)
                if record:
                    delta = (now - record["timestamp"]).total_seconds()
                    if record["username"] != username and delta <= CONFLICT_WINDOW_SECONDS:
                        conflicts.append(
                            {
                                "line": line,
                                "users": sorted({record["username"], username}),
                                "timestamp": now.isoformat(),
                            },
                        )
                self._conflicts[line] = {
                    "username": username,
                    "timestamp": now,
                }
            # Trim stale entries
            stale = [
                key
                for key, info in self._conflicts.items()
                if (now - info["timestamp"]).total_seconds() > CONFLICT_WINDOW_SECONDS
            ]
            for key in stale:
                self._conflicts.pop(key, None)
        return conflicts

    def broadcast_presence(self, socketio: SocketIO) -> None:
        socketio.emit(
            "presence:update",
            {"active_users": len(self._sessions)},
        )
