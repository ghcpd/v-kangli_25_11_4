"""Persistence layer for Task Loop."""

from __future__ import annotations

import json
import threading
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from werkzeug.security import check_password_hash, generate_password_hash


DEFAULT_STRUCTURE = {
    "document": {"content": "", "history": [], "last_version": 0},
    "users": {},
}


@dataclass
class VersionRecord:
    version: int
    username: str
    timestamp: str
    summary: str
    content: str


class DocumentStore:
    """Thread-safe JSON-backed storage for document and users."""

    def __init__(self, path: str, history_limit: int = 10) -> None:
        self.path = Path(path)
        self.history_limit = history_limit
        self._lock = threading.RLock()
        self._data: Dict[str, Any] = {}
        self._load()

    # ------------------------------------------------------------------
    # Internal helpers

    def _load(self) -> None:
        with self._lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            if not self.path.exists():
                self._data = json.loads(json.dumps(DEFAULT_STRUCTURE))
                self._save_locked()
            else:
                with self.path.open("r", encoding="utf-8") as fh:
                    try:
                        self._data = json.load(fh)
                    except json.JSONDecodeError:
                        self._data = json.loads(json.dumps(DEFAULT_STRUCTURE))
                        self._save_locked()
            doc = self._data.setdefault("document", {})
            doc.setdefault("content", "")
            doc.setdefault("history", [])
            if "last_version" not in doc:
                doc["last_version"] = len(doc.get("history", []))
            self._data.setdefault("users", {})

    def _save_locked(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("w", encoding="utf-8") as fh:
            json.dump(self._data, fh, indent=2)

    def _now(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    # ------------------------------------------------------------------
    # Public API

    def register_user(self, username: str, password: str) -> None:
        with self._lock:
            if username in self._data["users"]:
                raise ValueError("Username already exists.")
            self._data["users"][username] = {
                "password_hash": generate_password_hash(password),
                "created_at": self._now(),
            }
            self._save_locked()

    def verify_user(self, username: str, password: str) -> bool:
        with self._lock:
            user = self._data["users"].get(username)
            if not user:
                return False
            return check_password_hash(user["password_hash"], password)

    def has_user(self, username: str) -> bool:
        with self._lock:
            return username in self._data["users"]

    def get_state(self) -> tuple[str, List[Dict[str, Any]]]:
        with self._lock:
            return (
                self._data["document"].get("content", ""),
                list(self._data["document"].get("history", [])),
            )

    def get_history(self) -> List[Dict[str, Any]]:
        with self._lock:
            return list(self._data["document"].get("history", []))

    def _summarize_change(self, previous: str, current: str) -> str:
        if previous == current:
            return "No changes"
        import difflib

        diff = list(
            difflib.unified_diff(
                previous.splitlines(),
                current.splitlines(),
                lineterm="",
                n=2,
            )
        )
        if not diff:
            return "Edited document"
        return "\n".join(diff[:6])

    def update_document(self, username: str, new_content: str, client_timestamp: str | None = None) -> Dict[str, Any]:
        with self._lock:
            previous_content = self._data["document"].get("content", "")
            timestamp = self._now()
            summary = self._summarize_change(previous_content, new_content)

            document = self._data["document"]
            history: List[Dict[str, Any]] = document.setdefault("history", [])
            last_version = int(document.get("last_version", len(history)))
            version = last_version + 1
            document["last_version"] = version

            record = VersionRecord(
                version=version,
                username=username,
                timestamp=timestamp,
                summary=summary,
                content=new_content,
            )

            history.append({
                "version": version,
                "timestamp": record.timestamp,
                "username": record.username,
                "summary": record.summary,
                "client_timestamp": client_timestamp,
            })
            if len(history) > self.history_limit:
                del history[0 : len(history) - self.history_limit]

            document["content"] = new_content
            self._save_locked()

            return {
                "version": version,
                "username": record.username,
                "timestamp": record.timestamp,
                "summary": record.summary,
                "content": new_content,
            }
