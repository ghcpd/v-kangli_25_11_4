from task_loop.document import DocumentStore


def test_conflict_detection_same_line(tmp_path):
    path = tmp_path / "doc.json"
    store = DocumentStore(path, conflict_window=5.0, nearby_delta=0)

    _, _, conflict_first = store.apply_update("Line A", "alice", 1)
    assert conflict_first is None

    _, _, conflict_second = store.apply_update("Line B", "bob", 1)
    assert conflict_second is not None
    assert conflict_second["line"] == 1
    assert set(conflict_second["users"]) == {"alice", "bob"}


def test_conflict_detection_nearby_line(tmp_path):
    path = tmp_path / "doc2.json"
    store = DocumentStore(path, conflict_window=5.0, nearby_delta=1)

    store.apply_update("Line A", "alice", 2)
    _, _, conflict = store.apply_update("Line B", "bob", 3)
    assert conflict is not None
    assert set(conflict["users"]) == {"alice", "bob"}
