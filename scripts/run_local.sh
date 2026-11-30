#!/usr/bin/env bash
# Run the whole pipeline locally (Linux/macOS/Git Bash): venv, install, data, train, tests.
# Usage (from anywhere):  bash scripts/run_local.sh
set -euo pipefail
cd "$(dirname "$0")/.."

[ -d .venv ] || python3 -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate 2>/dev/null || source .venv/Scripts/activate

python -m pip install --upgrade pip
pip install -r requirements.txt

python data/generate_data.py
python -m app.train
python -m pytest -v

echo
echo "All steps passed. Start the API with: bash scripts/start_api.sh"
