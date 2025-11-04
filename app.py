"""Task Loop application entry point."""

from __future__ import annotations

import os

from taskloop import create_app, socketio


def main() -> None:
    app = create_app()
    port = int(os.environ.get("PORT", "5000"))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    socketio.run(app, host="0.0.0.0", port=port, debug=debug)


if __name__ == "__main__":
    main()
