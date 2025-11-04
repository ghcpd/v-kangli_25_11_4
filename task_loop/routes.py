"""Primary HTTP routes for Task Loop."""

from __future__ import annotations

from flask import Blueprint, current_app, jsonify, render_template
from flask_login import current_user, login_required

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
@login_required
def editor():
    state = current_app.document_store.get_state()
    return render_template("editor.html", document=state, user=current_user)


@main_bp.route("/api/history")
@login_required
def history():
    history_entries = list(current_app.document_store.get_history())
    return jsonify({"history": history_entries})


@main_bp.route("/api/document")
@login_required
def document():
    state = current_app.document_store.get_state()
    return jsonify(state)


@main_bp.route("/health")
def healthcheck():
    return {"status": "ok"}
