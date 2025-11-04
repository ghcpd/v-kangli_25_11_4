"""Task Loop application entry point."""

import os

from task_loop import create_app, socketio

app = create_app()


if __name__ == "__main__":
    port = int(os.environ.get("TASK_LOOP_PORT", "8000"))
    socketio.run(app, host="0.0.0.0", port=port)
