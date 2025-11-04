"""Application configuration settings for Task Loop."""

from __future__ import annotations

import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent


class BaseConfig:
    """Default configuration shared between environments."""

    SECRET_KEY = os.environ.get("TASK_LOOP_SECRET", "dev-secret-key")
    DOCUMENT_PATH = os.environ.get(
        "TASK_LOOP_DOCUMENT_PATH", str(BASE_DIR / "data" / "document.json")
    )
    USERS_PATH = os.environ.get(
        "TASK_LOOP_USERS_PATH", str(BASE_DIR / "data" / "users.json")
    )
    MAX_HISTORY = int(os.environ.get("TASK_LOOP_MAX_HISTORY", 10))
    CONFLICT_WINDOW_SECONDS = float(os.environ.get("TASK_LOOP_CONFLICT_WINDOW", 2.0))
    NEARBY_LINE_DELTA = int(os.environ.get("TASK_LOOP_NEARBY_DELTA", 1))
    SOCKETIO_ASYNC_MODE = os.environ.get("TASK_LOOP_SOCKETIO_MODE", "threading")
    JSON_INDENT = int(os.environ.get("TASK_LOOP_JSON_INDENT", 2))


class TestConfig(BaseConfig):
    """Configuration tuned for pytest-based executions."""

    TESTING = True
    WTF_CSRF_ENABLED = False
    SERVER_NAME = "localhost"
    # Ensure deterministic file paths under tests
    DOCUMENT_PATH = str(BASE_DIR / "data" / "document-test.json")
    USERS_PATH = str(BASE_DIR / "data" / "users-test.json")


class DevelopmentConfig(BaseConfig):
    DEBUG = True


class ProductionConfig(BaseConfig):
    DEBUG = False
    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True
