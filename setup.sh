#!/usr/bin/env bash
set -euo pipefail

python -m venv .venv

if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
  source .venv/Scripts/activate
else
  source .venv/bin/activate
fi

pip install --upgrade pip
pip install -r requirements.txt

echo "Virtual environment ready. Activate with 'source .venv/bin/activate' (Unix) or '.\\.venv\\Scripts\\activate' (Windows)."
