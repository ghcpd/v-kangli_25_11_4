from __future__ import annotations

import json
from pathlib import Path

import pytest

from taskloop.storage import DocumentStore


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def test_register_and_verify_user(tmp_path: Path) -> None:
    storage_path = tmp_path / "document.json"
    store = DocumentStore(str(storage_path))

    store.register_user("alice", "password123")
    assert store.verify_user("alice", "password123") is True
    assert store.verify_user("alice", "wrong") is False

    data = load_json(storage_path)
    assert "alice" in data["users"]


def test_update_document_creates_versions(tmp_path: Path) -> None:
    storage_path = tmp_path / "document.json"
    store = DocumentStore(str(storage_path), history_limit=3)

    for idx in range(5):
        store.update_document("alice", f"content {idx}")

    _, history = store.get_state()
    assert len(history) == 3
    versions = [entry["version"] for entry in history]
    assert versions == sorted(versions)
    assert versions[-1] == 5


def test_summary_includes_diff(tmp_path: Path) -> None:
    storage_path = tmp_path / "document.json"
    store = DocumentStore(str(storage_path))

    store.update_document("alice", "hello\nworld")
    result = store.update_document("alice", "hello\nTask Loop")

    assert "Task Loop" in result["summary"]
