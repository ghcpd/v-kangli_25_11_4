from __future__ import annotations

from datetime import datetime, timezone

from taskloop import create_app, socketio


def iso_now():
    return datetime.now(timezone.utc).isoformat()


def create_testing_app(tmp_path):
    document_path = tmp_path / "document.json"
    return create_app({
        "TESTING": True,
        "SECRET_KEY": "test-secret",
        "DOCUMENT_PATH": str(document_path),
    })


def test_registration_and_login_flow(tmp_path):
    app = create_testing_app(tmp_path)

    client = app.test_client()
    response = client.post(
        "/register",
        data={"username": "alice", "password": "Wonderland1"},
        follow_redirects=True,
    )
    assert response.status_code == 200

    response = client.post(
        "/login",
        data={"username": "alice", "password": "Wonderland1"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Collaborative Document" in response.data


def test_socket_document_update(tmp_path):
    app = create_testing_app(tmp_path)
    client = app.test_client()

    # Register and login user
    client.post(
        "/register",
        data={"username": "alice", "password": "Wonderland1"},
        follow_redirects=True,
    )
    client.post(
        "/login",
        data={"username": "alice", "password": "Wonderland1"},
        follow_redirects=True,
    )

    test_socket = socketio.test_client(app, flask_test_client=client)
    assert test_socket.is_connected()

    # Clear any initial presence events
    test_socket.get_received()

    test_socket.emit(
        "document_update",
        {"content": "Hello Task Loop", "line": 1, "client_timestamp": iso_now()},
    )
    socketio.sleep(0)

    content, history = app.config["DOCUMENT_STORE"].get_state()
    assert content == "Hello Task Loop"
    assert history[-1]["username"] == "alice"
    assert history[-1]["version"] >= 1

    test_socket.disconnect()
