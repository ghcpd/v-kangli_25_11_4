"""Task Loop application factory."""

from __future__ import annotations

from pathlib import Path
from typing import Optional, Union

from flask import Flask
from flask_login import LoginManager
from flask_socketio import SocketIO

from .config import BaseConfig
from .document import DocumentStore
from .sockets import register_socketio_handlers

socketio = SocketIO()
login_manager = LoginManager()
login_manager.login_view = "auth.login"


def create_app(config: Optional[Union[str, object]] = None) -> Flask:
    """Build and configure the Flask application instance."""

    app = Flask(
        __name__,
        template_folder=str(Path(__file__).resolve().parent.parent / "templates"),
        static_folder=str(Path(__file__).resolve().parent.parent / "static"),
    )

    app.config.from_object(BaseConfig)
    if config is not None:
        if isinstance(config, str):
            app.config.from_object(config)
        elif isinstance(config, dict):
            app.config.update(config)
        else:
            app.config.from_object(config)

    document_path = Path(app.config["DOCUMENT_PATH"]).resolve()
    document_store = DocumentStore(
        document_path,
        max_versions=app.config.get("MAX_HISTORY", 10),
        conflict_window=app.config.get("CONFLICT_WINDOW_SECONDS", 2.0),
        nearby_delta=app.config.get("NEARBY_LINE_DELTA", 1),
        json_indent=app.config.get("JSON_INDENT", 2),
    )
    app.document_store = document_store  # type: ignore[attr-defined]

    socketio.init_app(app, async_mode=app.config.get("SOCKETIO_ASYNC_MODE", "threading"))
    login_manager.init_app(app)

    from .auth import auth_bp, init_login  # Imported here to avoid circular imports
    from .routes import main_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)

    init_login(login_manager)
    app.socket_handlers = register_socketio_handlers(socketio, document_store)  # type: ignore[attr-defined]

    return app


__all__ = ["create_app", "socketio", "login_manager"]
