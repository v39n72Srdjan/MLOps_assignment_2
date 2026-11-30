"""FastAPI application that serves the trained model (trained on train_AB).

Start locally:  uvicorn app.api:app --reload
Interactive docs: http://127.0.0.1:8000/docs
"""

from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.inference import ModelService
from app.train import DEFAULT_MODEL_PATH

app = FastAPI(title="ML Model API", version="1.0.0")

_service: ModelService | None = None


def model_path() -> Path:
    """Model location; override with the MODEL_PATH environment variable."""
    return Path(os.environ.get("MODEL_PATH", DEFAULT_MODEL_PATH))


def get_service() -> ModelService | None:
    """Load the model on first use and cache it. Returns None if it is missing."""
    global _service
    if _service is None and model_path().exists():
        _service = ModelService.load(model_path())
    return _service


def reset_service() -> None:
    """Drop the cached model (used by tests)."""
    global _service
    _service = None


class PredictRequest(BaseModel):
    x1: float
    x2: float


class PredictResponse(BaseModel):
    prediction: int
    probability: float


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "model_loaded": get_service() is not None}


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest) -> PredictResponse:
    service = get_service()
    if service is None:
        raise HTTPException(status_code=503, detail="Model not available. Train it first.")
    return PredictResponse(**service.predict([request.x1, request.x2]))
