"""WSGI entry-point for production servers."""

from task_loop import create_app

app = create_app()
