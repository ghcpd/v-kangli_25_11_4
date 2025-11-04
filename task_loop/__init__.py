"""Application factory and shared extensions for Task Loop."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from flask import Flask
from flask_login import LoginManager
from flask_socketio import SocketIO

from .auth import UserManager
from .state import DocumentState
from .storage import DocumentStore

socketio = SocketIO(async_mode=os.environ.get("TASK_LOOP_ASYNC_MODE", "eventlet"))
login_manager = LoginManager()
login_manager.login_view = "main.login"


def create_app(config: dict[str, Any] | None = None) -> Flask:
    """Application factory used by tests and runtime."""
    app = Flask(__name__, instance_relative_config=False)
    secret = os.environ.get("TASK_LOOP_SECRET", "change-me")
    if not app.config.get("SECRET_KEY"):
        app.config["SECRET_KEY"] = secret

    if config:
        app.config.update(config)

    data_path = Path(app.root_path).parent / "data" / "document.json"
    store = DocumentStore(data_path)
    store.initialize()

    user_manager = UserManager(store)
    state = DocumentState(store)

    # Attach to app for access in blueprints and socket handlers
    app.document_store = store  # type: ignore[attr-defined]
    app.user_manager = user_manager  # type: ignore[attr-defined]
    app.document_state = state  # type: ignore[attr-defined]

    login_manager.init_app(app)
    socketio.init_app(app)

    from .routes import main_bp  # noqa: WPS433 (import after app init)
    from .sockets import register_socket_handlers  # noqa: WPS433

    app.register_blueprint(main_bp)
    register_socket_handlers(socketio, state)

    @login_manager.user_loader
    def load_user(user_id: str):  # pragma: no cover - thin wrapper
        return user_manager.get_user(user_id)

    return app
