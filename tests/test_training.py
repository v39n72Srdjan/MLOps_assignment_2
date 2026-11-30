import json

import joblib
import pandas as pd

from app import train
from data.generate_data import DATASETS, FEATURE_COLUMNS, TARGET_COLUMN, generate_data

# A model must reach at least this accuracy on data from its own distribution.
MIN_IN_DOMAIN_ACCURACY = 0.99


def test_dataset_generation_structure(tmp_path):
    paths = generate_data(tmp_path)
    assert set(paths) == set(DATASETS)
    for name, (n_rows, _seed) in DATASETS.items():
        df = pd.read_csv(paths[name])
        assert list(df.columns) == FEATURE_COLUMNS + [TARGET_COLUMN]
        assert len(df) == n_rows
        assert not df.isna().any().any()
        assert set(df[TARGET_COLUMN].unique()) <= {0, 1}


def test_dataset_generation_is_reproducible(tmp_path):
    first = generate_data(tmp_path / "a")
    second = generate_data(tmp_path / "b")
    for name in DATASETS:
        pd.testing.assert_frame_equal(pd.read_csv(first[name]), pd.read_csv(second[name]))


def test_training_and_serialization(artifacts):
    features, _ = train.load_dataset(artifacts["data_dir"] / "test_A.csv")
    for key in ("model_a_path", "model_ab_path"):
        assert artifacts[key].exists()
        model = joblib.load(artifacts[key])
        predictions = model.predict(features)
        assert len(predictions) == len(features)
        assert set(predictions) <= {0, 1}


def test_evaluation_metrics(artifacts):
    metrics_path = artifacts["metrics_path"]
    assert metrics_path.exists()
    metrics = json.loads(metrics_path.read_text())
    assert set(metrics) == {"train_A", "train_AB"}
    for per_test in metrics.values():
        assert set(per_test) == {"test_A", "test_B", "test_C"}
        for result in per_test.values():
            for key in ("accuracy", "precision", "recall", "f1"):
                assert 0.0 <= result[key] <= 1.0
    assert metrics["train_A"]["test_A"]["n_samples"] == 400
    assert metrics["train_A"]["test_A"]["accuracy"] > MIN_IN_DOMAIN_ACCURACY


def test_distribution_shift_is_visible(artifacts):
    """Model A fails on dataset B; training on A+B recovers it (the Assignment 1 finding)."""
    metrics = artifacts["metrics"]
    acc_a_on_a = metrics["train_A"]["test_A"]["accuracy"]
    acc_a_on_b = metrics["train_A"]["test_B"]["accuracy"]
    acc_ab_on_b = metrics["train_AB"]["test_B"]["accuracy"]
    assert acc_a_on_b < acc_a_on_a - 0.2
    assert acc_ab_on_b > acc_a_on_b + 0.1
