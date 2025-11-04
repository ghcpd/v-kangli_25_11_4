"""Persistence layer for Task Loop document content, history, and users."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from typing import Any

ISO_FORMAT = "%Y-%m-%dT%H:%M:%S.%fZ"
MAX_HISTORY = 10


class DocumentStore:
    """Persist document state and metadata to a JSON file."""

    def __init__(self, path: Path) -> None:
        self._path = path
        self._lock = Lock()
        self._data: dict[str, Any] | None = None

    def initialize(self) -> None:
        """Ensure the backing JSON file exists and load it into memory."""
        if not self._path.parent.exists():
            self._path.parent.mkdir(parents=True, exist_ok=True)
        if not self._path.exists():
            self._path.write_text(
                json.dumps(
                    {
                        "document": {
                            "content": "",
                            "updated_at": self._now_iso(),
                        },
                        "history": [],
                        "users": {},
                    },
                    indent=2,
                ),
                encoding="utf-8",
            )
        self._data = self._read()

    def _read(self) -> dict[str, Any]:
        return json.loads(self._path.read_text(encoding="utf-8"))

    def _write(self) -> None:
        assert self._data is not None, "Store not initialized"
        self._path.write_text(json.dumps(self._data, indent=2), encoding="utf-8")

    def _now_iso(self) -> str:
        return datetime.now(timezone.utc).strftime(ISO_FORMAT)

    def get_content(self) -> str:
        assert self._data is not None, "Store not initialized"
        return self._data["document"]["content"]

    def get_history(self) -> list[dict[str, Any]]:
        assert self._data is not None, "Store not initialized"
        return list(self._data["history"])

    def get_user(self, username: str) -> dict[str, Any] | None:
        assert self._data is not None, "Store not initialized"
        return self._data["users"].get(username)

    def save_user(self, username: str, password_hash: str) -> None:
        assert self._data is not None, "Store not initialized"
        with self._lock:
            self._data["users"][username] = {"password_hash": password_hash}
            self._write()

    def update_document(
        self,
        *,
        new_content: str,
        username: str,
        summary: str,
    ) -> dict[str, Any]:
        """Persist an update and append to history."""
        assert self._data is not None, "Store not initialized"
        with self._lock:
            version_record = {
                "username": username,
                "timestamp": self._now_iso(),
                "summary": summary,
            }
            self._data["document"] = {
                "content": new_content,
                "updated_at": version_record["timestamp"],
            }
            history = self._data["history"]
            history.append(version_record)
            self._data["history"] = history[-MAX_HISTORY:]
            self._write()
        return version_record

    def reload(self) -> None:
        """Refresh the in-memory cache from disk."""
        with self._lock:
            self._data = self._read()

    def snapshot(self) -> dict[str, Any]:
        """Return a deep copy of current state for API responses."""
        assert self._data is not None, "Store not initialized"
        with self._lock:
            return json.loads(json.dumps(self._data))
