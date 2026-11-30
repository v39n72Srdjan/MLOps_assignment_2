# Start the FastAPI server. Docs: http://127.0.0.1:8000/docs
# Trains the model first if models\model_AB.joblib does not exist yet.
$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
& .\.venv\Scripts\Activate.ps1

if (-not (Test-Path models\model_AB.joblib)) {
    python data/generate_data.py
    python -m app.train
}
uvicorn app.api:app --reload
