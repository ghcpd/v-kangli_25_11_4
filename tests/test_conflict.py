from __future__ import annotations

from datetime import datetime, timezone

from taskloop.conflict import ConflictTracker


def iso(dt):
    return dt.isoformat()


def test_conflict_detected_for_nearby_edits():
    tracker = ConflictTracker(window_seconds=3, proximity=0)
    base = datetime.now(timezone.utc)

    first = tracker.register_edit(5, "alice", iso(base))
    assert first is None

    second = tracker.register_edit(5, "bob", iso(base.replace(microsecond=1000)))
    assert second is not None
    assert second["line"] == 5
    assert set(second["users"]) == {"alice", "bob"}


def test_conflict_not_detected_for_distant_lines():
    tracker = ConflictTracker(window_seconds=3, proximity=0)
    now = datetime.now(timezone.utc)
    tracker.register_edit(5, "alice", iso(now))
    conflict = tracker.register_edit(6, "bob", iso(now))
    assert conflict is None
