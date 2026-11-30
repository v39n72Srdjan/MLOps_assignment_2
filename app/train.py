"""Train and evaluate the models.

Usage:  python -m app.train
Trains one model on train_A and one on train_AB, evaluates both on test_A,
test_B and test_C, and writes models/model_A.joblib, models/model_AB.joblib
and models/metrics.json. The API serves model_AB.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score

from data.generate_data import DATA_DIR, FEATURE_COLUMNS, TARGET_COLUMN

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "models"
MODEL_A_PATH = MODEL_DIR / "model_A.joblib"
MODEL_AB_PATH = MODEL_DIR / "model_AB.joblib"
DEFAULT_MODEL_PATH = MODEL_AB_PATH  # the model served by the API
DEFAULT_METRICS_PATH = MODEL_DIR / "metrics.json"

TRAIN_SETS = ["train_A", "train_AB"]
TEST_SETS = ["test_A", "test_B", "test_C"]


def load_dataset(path: Path | str) -> tuple[pd.DataFrame, pd.Series]:
    df = pd.read_csv(path)
    return df[FEATURE_COLUMNS], df[TARGET_COLUMN]


def train_model(features: pd.DataFrame, labels: pd.Series) -> LogisticRegression:
    model = LogisticRegression(random_state=42)
    model.fit(features, labels)
    return model


def evaluate_model(model, features: pd.DataFrame, labels: pd.Series) -> dict:
    predictions = model.predict(features)
    return {
        "accuracy": float(accuracy_score(labels, predictions)),
        "precision": float(precision_score(labels, predictions)),
        "recall": float(recall_score(labels, predictions)),
        "f1": float(f1_score(labels, predictions)),
        "n_samples": int(len(labels)),
    }


def save_model(model, path: Path | str) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, path)
    return path


def save_metrics(metrics: dict, path: Path | str) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(metrics, indent=2) + "\n")
    return path


def run(data_dir: Path | str = DATA_DIR, model_dir: Path | str = MODEL_DIR) -> dict:
    """Train both models, evaluate on all test sets, save models and metrics.

    Returns {"train_A": {"test_A": {...}, "test_B": {...}, "test_C": {...}}, "train_AB": {...}}.
    """
    data_dir, model_dir = Path(data_dir), Path(model_dir)
    tests = {name: load_dataset(data_dir / f"{name}.csv") for name in TEST_SETS}
    metrics: dict = {}
    for train_name in TRAIN_SETS:
        x_train, y_train = load_dataset(data_dir / f"{train_name}.csv")
        model = train_model(x_train, y_train)
        save_model(model, model_dir / f"model_{train_name.removeprefix('train_')}.joblib")
        metrics[train_name] = {
            test_name: evaluate_model(model, x_test, y_test)
            for test_name, (x_test, y_test) in tests.items()
        }
    save_metrics(metrics, model_dir / "metrics.json")
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default=DATA_DIR)
    parser.add_argument("--model-dir", default=MODEL_DIR)
    args = parser.parse_args()
    metrics = run(args.data_dir, args.model_dir)
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
