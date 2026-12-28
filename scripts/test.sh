#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
[[ -x .venv/bin/python ]] || { echo "Run bash scripts/setup.sh first"; exit 1; }
export QT_QPA_PLATFORM="${QT_QPA_PLATFORM:-offscreen}"
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python tools/platform_ui_smoke.py
.venv/bin/python tools/mock_macos_smoke.py
