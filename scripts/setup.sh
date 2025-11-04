#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
VENV_PATH="$PROJECT_ROOT/.venv"

python3 -m venv "$VENV_PATH"
source "$VENV_PATH/bin/activate"

pip install --upgrade pip
pip install -r "$PROJECT_ROOT/requirements.txt"

echo "Virtual environment created at $VENV_PATH"
echo "Run 'source $VENV_PATH/bin/activate' before launching the app."
