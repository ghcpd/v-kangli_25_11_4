"""Authentication utilities built on top of Flask-Login."""

from __future__ import annotations

from dataclasses import dataclass

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from .storage import DocumentStore


@dataclass
class User(UserMixin):
    """Simple user model backed by the persistent document store."""

    username: str

    @property
    def id(self) -> str:  # pragma: no cover - flask-login compatibility
        return self.username


class UserManager:
    """Handle user registration and lookup against the document store."""

    def __init__(self, store: DocumentStore) -> None:
        self._store = store

    def create_user(self, username: str, password: str) -> None:
        if self._store.get_user(username):
            raise ValueError("Username already exists")
        password_hash = generate_password_hash(password)
        self._store.save_user(username, password_hash)

    def validate_credentials(self, username: str, password: str) -> bool:
        user_record = self._store.get_user(username)
        if not user_record:
            return False
        return check_password_hash(user_record["password_hash"], password)

    def get_user(self, username: str) -> User | None:
        if not self._store.get_user(username):
            return None
        return User(username=username)
