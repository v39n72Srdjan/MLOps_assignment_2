# Run the whole pipeline locally (Windows PowerShell): venv, install, data, train, tests.
# Usage (from the repo root):  .\scripts\run_local.ps1
$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)

if (-not (Test-Path .venv)) { python -m venv .venv }
& .\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt

python data/generate_data.py
python -m app.train
python -m pytest -v
if ($LASTEXITCODE -ne 0) { throw "Tests failed" }

Write-Host "`nAll steps passed. Start the API with: .\scripts\start_api.ps1"
