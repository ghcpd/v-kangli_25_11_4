from taskloop.app.document_store import DocumentStore, CONFLICT_THRESHOLD_SECONDS
import time

def test_diff_summary_single_line():
    ds = DocumentStore()
    ds.content = 'a\nb\nc'
    result = ds.apply_edit('a\nb\nchanged', 'alice')
    assert result['summary'] == 'Line 3 updated'


def test_version_trim():
    ds = DocumentStore()
    ds.content = ''
    for i in range(12):
        ds.apply_edit(f'{i}', f'user{i%3}')
    assert len(ds.history) == 10


def test_conflict_detection():
    ds = DocumentStore()
    ds.content = 'line1'

    first = ds.apply_edit('line1 changed', 'alice')
    assert first['conflicts'] == []
    # Immediate edit by bob - should conflict for changed line 1 (index 0)
    second = ds.apply_edit('line1 changed again', 'bob')
    assert len(second['conflicts']) == 1
    assert second['conflicts'][0]['previous_user'] == 'alice'


def test_no_conflict_after_threshold():
    ds = DocumentStore()
    ds.content = 'x'
    ds.apply_edit('x1', 'alice')
    time.sleep(CONFLICT_THRESHOLD_SECONDS + 1)
    r = ds.apply_edit('x2', 'bob')
    assert r['conflicts'] == []
