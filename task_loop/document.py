"""Document persistence and conflict detection logic."""

from __future__ import annotations

import json
import threading
from collections import deque
from pathlib import Path
from typing import Any, Deque, Dict, Iterable, Optional, Tuple

from .utils import json_clone, monotonic_ts, summarize_diff, utc_timestamp


class DocumentStore:
    """Thread-safe interface for managing document state."""

    def __init__(
        self,
        path: Path,
        max_versions: int = 10,
        conflict_window: float = 2.0,
        nearby_delta: int = 1,
        json_indent: int = 2,
    ) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.max_versions = max_versions
        self.conflict_window = conflict_window
        self.nearby_delta = nearby_delta
        self.json_indent = json_indent
        self._lock = threading.RLock()
        self._recent_edits: Deque[Dict[str, Any]] = deque()
        self._state: Dict[str, Any] = {"content": "", "history": []}
        self._version = 0
        self.load()

    # ------------------------------------------------------------------
    # Persistence helpers
    # ------------------------------------------------------------------
    def load(self) -> None:
        """Load JSON state from disk, creating the file if necessary."""

        if self.path.exists():
            try:
                with self.path.open("r", encoding="utf-8") as fh:
                    payload = json.load(fh)
                    self._state["content"] = payload.get("content", "")
                    history = payload.get("history", [])
                    if not isinstance(history, list):
                        history = []
                    self._state["history"] = history[-self.max_versions :]
                    if history:
                        last = self._state["history"][-1]
                        self._version = int(last.get("version", len(self._state["history"])) )
                    else:
                        self._version = 0
            except json.JSONDecodeError:
                # File is unreadable; reset to default state
                self._state = {"content": "", "history": []}
                self._version = 0
                self.save()
        else:
            self.save()  # Writes the default state

    def save(self) -> None:
        """Persist the current state to disk atomically."""

        with self._lock:
            payload = json_clone(self._state)
            tmp_path = self.path.with_suffix(".tmp")
            with tmp_path.open("w", encoding="utf-8") as fh:
                json.dump(payload, fh, indent=self.json_indent, ensure_ascii=False)
            tmp_path.replace(self.path)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def get_state(self) -> Dict[str, Any]:
        with self._lock:
            return json_clone(self._state)

    def get_history(self) -> Iterable[Dict[str, Any]]:
        with self._lock:
            return list(self._state.get("history", []))

    def reset(self, content: str = "") -> None:
        with self._lock:
            self._state = {"content": content, "history": []}
            self._version = 0
            self._recent_edits.clear()
            self.save()

    def apply_update(
        self,
        new_content: str,
        username: str,
        line_index: Optional[int],
    ) -> Tuple[Dict[str, Any], Dict[str, Any], Optional[Dict[str, Any]]]:
        """Apply a Last-Write-Wins update and return state, version, and conflict."""

        with self._lock:
            old_content = self._state.get("content", "")
            summary = summarize_diff(old_content, new_content)
            timestamp = utc_timestamp()
            self._version += 1
            version_entry = {
                "version": self._version,
                "username": username,
                "timestamp": timestamp,
                "summary": summary,
                "line_index": line_index,
            }
            history = self._state.setdefault("history", [])
            history.append(version_entry)
            if len(history) > self.max_versions:
                history[:] = history[-self.max_versions :]
            self._state["content"] = new_content
            self.save()
            conflict_payload = self._detect_conflict(username, line_index, timestamp)
            state_snapshot = json_clone(self._state)
            return state_snapshot, version_entry, conflict_payload

    # ------------------------------------------------------------------
    # Conflict detection helpers
    # ------------------------------------------------------------------
    def _detect_conflict(
        self, username: str, line_index: Optional[int], timestamp: str
    ) -> Optional[Dict[str, Any]]:
        now = monotonic_ts()
        self._prune_recent_edits(now)
        if line_index is None:
            self._recent_edits.append(
                {"username": username, "line_index": None, "timestamp": now}
            )
            return None

        conflicts = [
            entry
            for entry in self._recent_edits
            if entry["username"] != username
            and entry["line_index"] is not None
            and abs(entry["line_index"] - line_index) <= self.nearby_delta
        ]

        self._recent_edits.append(
            {"username": username, "line_index": line_index, "timestamp": now}
        )

        if conflicts:
            users = sorted({c["username"] for c in conflicts} | {username})
            return {"line": line_index, "users": users, "timestamp": timestamp}
        return None

    def _prune_recent_edits(self, now: float) -> None:
        while self._recent_edits and now - self._recent_edits[0]["timestamp"] > self.conflict_window:
            self._recent_edits.popleft()
