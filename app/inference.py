"""Load a trained model and run predictions on it."""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

import joblib
import pandas as pd

from data.generate_data import FEATURE_COLUMNS


class ModelService:
    """Thin wrapper around a trained scikit-learn classifier."""

    def __init__(self, model) -> None:
        self.model = model

    @classmethod
    def load(cls, path: Path | str) -> "ModelService":
        return cls(joblib.load(path))

    def predict(self, features: Sequence[float]) -> dict:
        if len(features) != len(FEATURE_COLUMNS):
            raise ValueError(f"Expected {len(FEATURE_COLUMNS)} features, got {len(features)}")
        frame = pd.DataFrame([list(features)], columns=FEATURE_COLUMNS)
        prediction = int(self.model.predict(frame)[0])
        probabilities = self.model.predict_proba(frame)[0]
        class_index = list(self.model.classes_).index(prediction)
        return {"prediction": prediction, "probability": float(probabilities[class_index])}
