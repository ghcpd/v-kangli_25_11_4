"""Utility helpers for Task Loop."""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from difflib import unified_diff
from typing import Iterable, List


def utc_timestamp() -> str:
    """Return the current UTC timestamp formatted as ISO-8601."""

    return datetime.now(timezone.utc).isoformat()


def summarize_diff(old: str, new: str, max_lines: int = 6) -> str:
    """Produce a short unified diff summary between two text blobs."""

    diff_lines: Iterable[str] = unified_diff(
        old.splitlines(),
        new.splitlines(),
        lineterm="",
        fromfile="previous",
        tofile="current",
    )
    # Limit to the most relevant portion for quick display
    limited: List[str] = []
    for idx, line in enumerate(diff_lines):
        if idx >= max_lines:
            limited.append("...")
            break
        limited.append(line)
    return "\n".join(limited) if limited else "No changes"


def json_clone(data):
    """Deep copy a JSON-serializable structure via serialization."""

    return json.loads(json.dumps(data))


def monotonic_ts() -> float:
    """Expose a wrapper around time.monotonic for easier testing."""

    return time.monotonic()
