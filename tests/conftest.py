"""Shared fixtures: tests create their own data and models, so they work in CI."""

import json

import pytest

from app import train
from data.generate_data import generate_data


@pytest.fixture(scope="session")
def artifacts(tmp_path_factory):
    base = tmp_path_factory.mktemp("ml")
    data_dir = base / "data"
    model_dir = base / "models"
    generate_data(data_dir)
    metrics = train.run(data_dir, model_dir)
    return {
        "data_dir": data_dir,
        "model_dir": model_dir,
        "model_a_path": model_dir / "model_A.joblib",
        "model_ab_path": model_dir / "model_AB.joblib",
        "metrics_path": model_dir / "metrics.json",
        "metrics": metrics,
    }
