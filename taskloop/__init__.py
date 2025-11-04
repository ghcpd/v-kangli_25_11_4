"""Task Loop Flask application factory and Socket.IO integration."""

from __future__ import annotations

import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from flask import Flask, flash, redirect, render_template, request, url_for
from flask_login import (LoginManager, UserMixin, current_user, login_required,
                         login_user, logout_user)
from flask_socketio import SocketIO, emit

from .conflict import ConflictTracker
from .storage import DocumentStore


socketio = SocketIO(async_mode="threading", cors_allowed_origins="*")


class TaskLoopUser(UserMixin):
    """Simple user model backed by DocumentStore."""

    def __init__(self, username: str) -> None:
        self.id = username


def create_app(test_config: dict[str, Any] | None = None) -> Flask:
    """Application factory for Task Loop."""

    project_root = Path(__file__).resolve().parent.parent
    app = Flask(
        __name__,
        static_folder=str(project_root / "static"),
        template_folder=str(project_root / "templates"),
    )

    socketio.init_app(app, manage_session=False)
    app.config.update(
        SECRET_KEY=os.environ.get("TASK_LOOP_SECRET", "dev-secret-key"),
        DOCUMENT_PATH=str(project_root / "data" / "document.json"),
    )

    if test_config:
        app.config.update(test_config)

    store = DocumentStore(app.config["DOCUMENT_PATH"])
    app.config["DOCUMENT_STORE"] = store

    login_manager = LoginManager()
    login_manager.login_view = "login"
    login_manager.init_app(app)

    conflict_tracker = ConflictTracker()
    app.config["CONFLICT_TRACKER"] = conflict_tracker

    @login_manager.user_loader
    def load_user(username: str) -> TaskLoopUser | None:
        if store.has_user(username):
            return TaskLoopUser(username)
        return None

    @app.route("/")
    def index() -> Any:
        if current_user.is_authenticated:
            return redirect(url_for("editor"))
        return redirect(url_for("login"))

    @app.route("/register", methods=["GET", "POST"])
    def register() -> Any:
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "").strip()
            if not username or not password:
                flash("Username and password are required.", "error")
            else:
                try:
                    store.register_user(username, password)
                except ValueError as exc:
                    flash(str(exc), "error")
                else:
                    flash("Registration successful. Please log in.", "success")
                    return redirect(url_for("login"))
        return render_template("register.html")

    @app.route("/login", methods=["GET", "POST"])
    def login() -> Any:
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "").strip()
            if store.verify_user(username, password):
                user = TaskLoopUser(username)
                login_user(user)
                flash("Welcome back!", "success")
                return redirect(url_for("editor"))
            flash("Invalid username or password.", "error")
        return render_template("login.html")

    @app.route("/logout")
    @login_required
    def logout() -> Any:
        logout_user()
        flash("You have been logged out.", "info")
        return redirect(url_for("login"))

    @app.route("/editor")
    @login_required
    def editor() -> Any:
        return render_template("editor.html", username=current_user.id)

    connected_users: dict[str, str] = {}

    @socketio.on("connect")
    def handle_connect() -> None:
        if not current_user.is_authenticated:
            return
        connected_users[request.sid] = current_user.id
        emit(
            "presence_update",
            {"count": len(set(connected_users.values())), "users": sorted(set(connected_users.values()))},
            broadcast=True,
        )

    @socketio.on("disconnect")
    def handle_disconnect() -> None:
        username = connected_users.pop(request.sid, None)
        if username:
            emit(
                "presence_update",
                {"count": len(set(connected_users.values())), "users": sorted(set(connected_users.values()))},
                broadcast=True,
            )

    @socketio.on("request_document")
    def handle_request_document() -> None:
        content, history = store.get_state()
        emit("document_state", {
            "content": content,
            "history": history,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })

    @socketio.on("document_update")
    def handle_document_update(payload: dict[str, Any]) -> None:
        if not current_user.is_authenticated:
            return
        content = payload.get("content", "")
        line = int(payload.get("line", 1))
        client_ts = payload.get("client_timestamp")
        username = current_user.id

        update_record = store.update_document(username, content, client_ts)

        server_ts = update_record["timestamp"]
        conflict = conflict_tracker.register_edit(line=line, username=username, timestamp=server_ts)

        emit("document_state", {
            "content": update_record["content"],
            "history": store.get_history(),
            "version": update_record["version"],
            "timestamp": server_ts,
        }, broadcast=True, include_self=True)

        if conflict:
            conflict_payload = {
                "line": conflict["line"],
                "users": conflict["users"],
                "timestamp": server_ts,
            }
            emit("conflict", conflict_payload, broadcast=True, include_self=True)

    return app


__all__ = ["create_app", "socketio", "TaskLoopUser"]
