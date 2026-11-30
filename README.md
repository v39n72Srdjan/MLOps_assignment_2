# Assignment 2 – Continuous Integration for an ML Application

The Assignment 1 experiment (binary classification on datasets A, B and C with
different decision boundaries) wrapped in a FastAPI REST API and a GitHub Actions
CI pipeline. A logistic regression is trained on `train_A` and on `train_AB`, and
both are evaluated on `test_A`, `test_B` and `test_C`. The API serves the `train_AB` model.

## Layout

```
.github/workflows/ci.yml   CI pipeline
app/train.py               trains both models, evaluates them, writes models/*.joblib and metrics.json
app/inference.py           loads a model and predicts
app/predict.py             command line prediction
app/api.py                 FastAPI app (/health, /predict, /docs)
data/generate_data.py      creates the five CSV datasets (from Assignment 1)
tests/                     pytest tests (data, training, metrics, API)
scripts/                   helper scripts (see below)
```

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python data/generate_data.py
python -m app.train
python -m pytest -v
uvicorn app.api:app --reload      # docs at http://127.0.0.1:8000/docs
```

## Helper scripts

PowerShell versions (Windows) and bash versions (`.sh`) live in `scripts/`:

| Script | Purpose |
| --- | --- |
| `run_local` | venv, install, generate data, train, run tests |
| `start_api` | start the API (trains first if no model exists) |
| `push_to_github.ps1 -RepoUrl <url>` | first push of the project to an empty GitHub repo |
| `failure_test break` / `restore` | break or restore one test, commit and push (report section 6) |
| `metrics_summary.py` | prints the metrics as a markdown table (used by CI) |

## API

```bash
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" \
  -d '{"x1": 1.2, "x2": -0.5}'
```

## CI

Every push to `main` runs: checkout, Python 3.12, install, generate data, train and
evaluate, pytest, package, upload artifact `ml-app-package`.
