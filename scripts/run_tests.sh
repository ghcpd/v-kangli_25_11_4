#!/usr/bin/env bash
set -euo pipefail

if [[ -d .venv ]]; then
  if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
    source .venv/Scripts/activate
  else
    source .venv/bin/activate
  fi
fi

pytest --maxfail=1 --disable-warnings -q "$@"
