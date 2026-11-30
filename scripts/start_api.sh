#!/usr/bin/env bash
# Start the FastAPI server. Docs: http://127.0.0.1:8000/docs
set -euo pipefail
cd "$(dirname "$0")/.."
# shellcheck disable=SC1091
source .venv/bin/activate 2>/dev/null || source .venv/Scripts/activate

if [ ! -f models/model_AB.joblib ]; then
    python data/generate_data.py
    python -m app.train
fi
uvicorn app.api:app --reload
