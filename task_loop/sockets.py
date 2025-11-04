"""Socket.IO event handlers for realtime collaboration."""

from __future__ import annotations

import difflib
from typing import Any

from flask import request
from flask_login import current_user
from flask_socketio import SocketIO, emit

from .state import DocumentState


def _changed_lines(old: str, new: str) -> list[int]:
    old_lines = old.splitlines()
    new_lines = new.splitlines()
    diff = difflib.ndiff(old_lines, new_lines)
    changed: set[int] = set()
    line_idx_old = 0
    line_idx_new = 0
    for token in diff:
        code = token[:2]
        if code == "  ":
            line_idx_old += 1
            line_idx_new += 1
        elif code == "- ":
            changed.add(line_idx_old)
            line_idx_old += 1
        elif code == "+ ":
            changed.add(line_idx_new)
            line_idx_new += 1
        else:
            line_idx_old += 1
            line_idx_new += 1
    return sorted(changed)


def _summarize_change(old: str, new: str) -> str:
    diff = list(difflib.unified_diff(old.splitlines(), new.splitlines(), lineterm=""))
    if not diff:
        return "No visible change"
    preview = " | ".join(diff[:4])
    return preview[:240]


def register_socket_handlers(socketio: SocketIO, state: DocumentState) -> None:
    store = state.store

    @socketio.on("connect")
    def on_connect():  # pragma: no cover - exercised in integration only
        state.register_session(request.sid)
        state.broadcast_presence(socketio)
        emit("document:sync", {"content": store.get_content()})

    @socketio.on("disconnect")
    def on_disconnect():  # pragma: no cover - exercised in integration only
        state.remove_session(request.sid)
        state.broadcast_presence(socketio)

    @socketio.on("document:update")
    def on_document_update(payload: dict[str, Any]):
        if not isinstance(payload, dict):
            emit("document:error", {"message": "Invalid payload"})
            return
        username = payload.get("username") or getattr(current_user, "id", None)
        if not username:
            emit("document:error", {"message": "Authentication required"})
            return
        new_content = payload.get("content", "")
        old_content = store.get_content()
        summary = _summarize_change(old_content, new_content)
        recorded = store.update_document(new_content=new_content, username=username, summary=summary)
        lines = payload.get("changed_lines") or _changed_lines(old_content, new_content)
        conflicts = state.detect_conflicts(username, lines)
        emit(
            "document:sync",
            {
                "content": new_content,
                "version": recorded,
            },
            broadcast=True,
            include_self=False,
        )
        emit(
            "history:update",
            {
                "history": store.get_history(),
            },
            broadcast=True,
        )
        if conflicts:
            emit("document:conflict", {"conflicts": conflicts}, broadcast=True)

    @socketio.on("history:request")
    def on_history_request():
        emit("history:update", {"history": store.get_history()})
