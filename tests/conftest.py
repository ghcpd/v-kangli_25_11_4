import json
from pathlib import Path

import pytest

from task_loop import create_app, socketio


@pytest.fixture()
def app(tmp_path):
    document_path = tmp_path / "document.json"
    users_path = tmp_path / "users.json"
    config = {
        "TESTING": True,
        "SECRET_KEY": "test-secret",
        "DOCUMENT_PATH": str(document_path),
        "USERS_PATH": str(users_path),
        "MAX_HISTORY": 10,
        "CONFLICT_WINDOW_SECONDS": 5.0,
        "NEARBY_LINE_DELTA": 1,
    }
    application = create_app(config)

    with application.app_context():
        application.document_store.reset("")

    yield application


@pytest.fixture()
def client(app):
    return app.test_client()

@pytest.fixture()
def auth_helper(client):
    class AuthHelper:
        def register(self, username: str = "alice", password: str = "secret123"):
            return client.post(
                "/register",
                data={
                    "username": username,
                    "password": password,
                    "confirm": password,
                },
                follow_redirects=True,
            )

        def login(self, username: str = "alice", password: str = "secret123"):
            return client.post(
                "/login",
                data={"username": username, "password": password},
                follow_redirects=True,
            )

    return AuthHelper()
