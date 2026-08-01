#!/bin/sh

# Cross-platform POSIX launcher for deepseek-vision.
# The script resolves describe.py relative to itself, not the current directory.
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
SCRIPT_PATH="$SCRIPT_DIR/describe.py"

if command -v python3 >/dev/null 2>&1; then
    PYTHON_BIN=python3
elif command -v python >/dev/null 2>&1; then
    PYTHON_BIN=python
else
    echo "deepseek-vision: Python 3 was not found." >&2
    echo "Install Python 3, then run this launcher again." >&2
    exit 127
fi

exec "$PYTHON_BIN" "$SCRIPT_PATH" "$@"
