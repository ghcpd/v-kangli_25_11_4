from pathlib import Path

import pytest

from task_loop.state import DocumentState
from task_loop.storage import DocumentStore, MAX_HISTORY


@pytest.fixture()
def store(tmp_path: Path) -> DocumentStore:
    path = tmp_path / "document.json"
    instance = DocumentStore(path)
    instance.initialize()
    return instance


def test_update_document_trims_history(store: DocumentStore) -> None:
    for idx in range(MAX_HISTORY + 2):
        store.update_document(new_content=f"content {idx}", username="alice", summary=f"change {idx}")
    history = store.get_history()
    assert len(history) == MAX_HISTORY
    assert history[-1]["summary"] == f"change {MAX_HISTORY + 1}"


def test_user_roundtrip(store: DocumentStore) -> None:
    store.save_user("bob", "hashed")
    raw = store.snapshot()
    assert raw["users"]["bob"]["password_hash"] == "hashed"
    assert store.get_user("bob")["password_hash"] == "hashed"


def test_conflict_detection(store: DocumentStore) -> None:
    state = DocumentState(store)
    no_conflict = state.detect_conflicts("alice", [0, 1])
    assert not no_conflict
    conflict = state.detect_conflicts("bob", [1])
    assert conflict
    assert conflict[0]["line"] == 1
    assert set(conflict[0]["users"]) == {"alice", "bob"}


def test_snapshot_returns_copy(store: DocumentStore) -> None:
    snapshot = store.snapshot()
    snapshot["document"]["content"] = "tampered"
    assert store.get_content() == ""
