#!/usr/bin/env bash
# Optional launcher. Activate the venv first, then this uses your current `python` (the venv one).
# Example: source .venv/bin/activate && ./start.sh
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
exec python run.py "$@"
