"""Authentication blueprint for Task Loop using Flask-Login."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Optional

from flask import (Blueprint, Response, current_app, flash, redirect,
                   render_template, request, url_for)
from flask_login import (LoginManager, UserMixin, current_user, login_required,
                         login_user, logout_user)
from werkzeug.security import check_password_hash, generate_password_hash


class LocalUser(UserMixin):
    """Simple user model backed by JSON storage."""

    def __init__(self, username: str, password_hash: str) -> None:
        self.id = username
        self.username = username
        self.password_hash = password_hash

    @property
    def display(self) -> str:
        return self.username


def _users_path() -> Path:
    return Path(current_app.config["USERS_PATH"]).resolve()


def _load_users() -> Dict[str, Dict[str, str]]:
    path = _users_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text("{}", encoding="utf-8")
        return {}
    try:
        with path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
            if isinstance(data, dict):
                return data
    except json.JSONDecodeError:
        pass
    path.write_text("{}", encoding="utf-8")
    return {}


def _save_users(users: Dict[str, Dict[str, str]]) -> None:
    path = _users_path()
    tmp_path = path.with_suffix(".tmp")
    with tmp_path.open("w", encoding="utf-8") as fh:
        json.dump(users, fh, indent=current_app.config.get("JSON_INDENT", 2))
    tmp_path.replace(path)


def _get_user(username: str) -> Optional[LocalUser]:
    users = _load_users()
    record = users.get(username)
    if not record:
        return None
    return LocalUser(username=username, password_hash=record["password_hash"])


def init_login(login_manager: LoginManager) -> None:
    """Register the Flask-Login user loader."""

    @login_manager.user_loader
    def load_user(username: str) -> Optional[LocalUser]:  # type: ignore[override]
        return _get_user(username)


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login() -> Response:
    if current_user.is_authenticated:
        return redirect(url_for("main.editor"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = _get_user(username)
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash("Welcome back, {}!".format(username), "success")
            return redirect(request.args.get("next") or url_for("main.editor"))
        flash("Invalid username or password", "danger")

    return render_template("login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register() -> Response:
    if current_user.is_authenticated:
        return redirect(url_for("main.editor"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")

        if not username or not password:
            flash("Username and password are required", "warning")
        elif password != confirm:
            flash("Passwords do not match", "warning")
        elif _get_user(username):
            flash("Username already exists", "warning")
        else:
            users = _load_users()
            users[username] = {"password_hash": generate_password_hash(password)}
            _save_users(users)
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("auth.login"))

    return render_template("register.html")


@auth_bp.route("/logout")
@login_required
def logout() -> Response:
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))


__all__ = ["auth_bp", "init_login", "LocalUser"]
