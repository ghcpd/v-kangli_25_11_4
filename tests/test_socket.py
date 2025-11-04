from unittest.mock import ANY, patch

import pytest

from flask import request

from task_loop import socketio


@pytest.mark.usefixtures("app")
def test_socket_edit_handler_emits_update(app):
    handlers = app.socket_handlers

    with app.test_request_context("/"):
        with patch.object(socketio, "emit") as mock_emit:
            handlers["edit_document"]({"content": "Hello", "line": 0, "username": "alice"})

            mock_emit.assert_any_call(
                "document_update",
                ANY,
            )

    state = app.document_store.get_state()
    assert state["content"] == "Hello"
    assert state["history"][-1]["username"] == "alice"


@pytest.mark.usefixtures("app")
def test_socket_conflict_detection_emits_alert(app):
    handlers = app.socket_handlers

    with app.test_request_context("/"):
        handlers["edit_document"]({"content": "Line A", "line": 1, "username": "alice"})

    with app.test_request_context("/"):
        with patch.object(socketio, "emit") as mock_emit:
            handlers["edit_document"]({"content": "Line B", "line": 1, "username": "bob"})
            assert any(call.args[0] == "conflict_alert" for call in mock_emit.call_args_list)


@pytest.mark.usefixtures("app")
def test_socket_history_request_targets_sid(app):
    handlers = app.socket_handlers

    with app.test_request_context("/"):
        request.sid = "test-sid"
        with patch.object(socketio, "emit") as mock_emit:
            handlers["request_history"]()
            mock_emit.assert_called_with(
                "history_snapshot",
                ANY,
                to="test-sid",
            )
