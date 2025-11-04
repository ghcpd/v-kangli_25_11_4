"""Socket.IO event handlers for Task Loop."""

from __future__ import annotations

from typing import Any, Dict

from flask import request
from flask_login import current_user
from flask_socketio import SocketIO, emit

from .document import DocumentStore


def register_socketio_handlers(socketio: SocketIO, store: DocumentStore) -> None:
    """Bind Socket.IO events against the provided ``socketio`` instance."""

    presence_state: Dict[str, int] = {"count": 0}

    def handle_connect():
        presence_state["count"] += 1
        socketio.emit(
            "presence_update",
            {"count": presence_state["count"]},
        )
        emit("document_bootstrap", store.get_state())

    def handle_disconnect():
        presence_state["count"] = max(presence_state["count"] - 1, 0)
        socketio.emit(
            "presence_update",
            {"count": presence_state["count"]},
        )

    def handle_edit(data: Dict[str, Any]):
        if not isinstance(data, dict):
            return

        content = data.get("content", "")
        line_index = data.get("line")
        username = data.get("username") or getattr(current_user, "username", "anonymous")

        state, version_entry, conflict_info = store.apply_update(content, username, line_index)

        payload = {
            "content": state.get("content", ""),
            "history": state.get("history", []),
            "version": version_entry,
        }
        socketio.emit("document_update", payload)

        if conflict_info:
            socketio.emit("conflict_alert", conflict_info)

    def handle_history_request():
        socketio.emit(
            "history_snapshot",
            {"history": list(store.get_history())},
            to=request.sid,
        )

    def handle_presence_ping():
        socketio.emit(
            "presence_update",
            {"count": max(presence_state["count"], 0)},
            to=request.sid,
        )

    socketio.on_event("connect", handle_connect)
    socketio.on_event("disconnect", handle_disconnect)
    socketio.on_event("edit_document", handle_edit)
    socketio.on_event("request_history", handle_history_request)
    socketio.on_event("ping_presence", handle_presence_ping)

    return {
        "connect": handle_connect,
        "disconnect": handle_disconnect,
        "edit_document": handle_edit,
        "request_history": handle_history_request,
        "ping_presence": handle_presence_ping,
    }


__all__ = ["register_socketio_handlers"]
