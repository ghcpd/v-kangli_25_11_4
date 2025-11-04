"""Conflict detection utilities for Task Loop."""

from __future__ import annotations

import threading
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, List, Optional


@dataclass
class EditEvent:
    line: int
    username: str
    timestamp: datetime


class ConflictTracker:
    """Detects conflicting edits occurring close together in the document."""

    def __init__(self, window_seconds: float = 2.0, proximity: int = 1) -> None:
        self.window = window_seconds
        self.proximity = proximity
        self._lock = threading.RLock()
        self._recent: Dict[int, List[EditEvent]] = {}

    def register_edit(self, line: int, username: str, timestamp: str) -> Optional[dict]:
        """Record an edit and return conflict details when detected."""

        event_time = datetime.fromisoformat(timestamp)

        with self._lock:
            self._purge_expired(event_time)

            conflicting_users: set[str] = set()
            for tracked_line in range(line - self.proximity, line + self.proximity + 1):
                for existing in self._recent.get(tracked_line, []):
                    delta = (event_time - existing.timestamp).total_seconds()
                    if delta <= self.window and existing.username != username:
                        conflicting_users.add(existing.username)

            self._recent.setdefault(line, []).append(
                EditEvent(line=line, username=username, timestamp=event_time)
            )

            if conflicting_users:
                users = sorted(conflicting_users | {username})
                return {"line": line, "users": users}
            return None

    def _purge_expired(self, now: datetime) -> None:
        cutoff = now - timedelta(seconds=self.window)
        to_remove = []
        for line, events in self._recent.items():
            filtered = [ev for ev in events if ev.timestamp >= cutoff]
            if filtered:
                self._recent[line] = filtered
            else:
                to_remove.append(line)
        for line in to_remove:
            self._recent.pop(line, None)
    # Remove stale line buckets
