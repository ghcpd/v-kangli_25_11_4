"""HTTP routes for Task Loop."""

from __future__ import annotations

from flask import Blueprint, Response, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from .auth import User
from .storage import DocumentStore

main_bp = Blueprint("main", __name__)


def _store() -> DocumentStore:
    from flask import current_app

    return current_app.document_store  # type: ignore[attr-defined]


@main_bp.route("/")
@login_required
def index() -> str:
    return render_template(
        "editor.html",
        username=current_user.id,
        content=_store().get_content(),
        history=_store().get_history(),
    )


@main_bp.route("/login", methods=["GET", "POST"])
def login() -> str | Response:
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user_manager = _user_manager()
        if user_manager.validate_credentials(username, password):
            login_user(User(username))
            return redirect(url_for("main.index"))
        flash("Invalid username or password", "error")
    return render_template("login.html")


@main_bp.route("/register", methods=["GET", "POST"])
def register() -> str | Response:
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")
        if not username or not password:
            flash("Username and password are required", "error")
        elif password != confirm:
            flash("Passwords do not match", "error")
        else:
            user_manager = _user_manager()
            try:
                user_manager.create_user(username, password)
            except ValueError:
                flash("Username already exists", "error")
            else:
                flash("Account created. Please log in.", "success")
                return redirect(url_for("main.login"))
    return render_template("register.html")


@main_bp.route("/logout")
@login_required
def logout() -> Response:
    logout_user()
    return redirect(url_for("main.login"))


@main_bp.route("/api/history")
@login_required
def history_api() -> Response:
    return jsonify({"history": _store().get_history()})


def _user_manager():
    from flask import current_app

    return current_app.user_manager  # type: ignore[attr-defined]
