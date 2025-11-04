from task_loop.document import DocumentStore
from task_loop.utils import summarize_diff


def test_document_store_versioning(tmp_path):
    path = tmp_path / "document.json"
    store = DocumentStore(path, max_versions=3, conflict_window=10.0)

    for idx in range(5):
      store.apply_update(f"Line {idx}", "user", idx)

    history = list(store.get_history())
    assert len(history) == 3
    assert history[-1]["version"] == 5
    assert history[-1]["username"] == "user"
    assert store.get_state()["content"] == "Line 4"


def test_summarize_diff_generates_output():
    old = "Hello\nWorld"
    new = "Hello\nTask Loop"
    diff = summarize_diff(old, new)
    assert "-World" in diff
    assert "+Task Loop" in diff
