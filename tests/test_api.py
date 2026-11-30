import pytest
from fastapi.testclient import TestClient

from app import api
from app.inference import ModelService

SAMPLE = {"x1": 1.2, "x2": -0.5}


@pytest.fixture
def client(artifacts, monkeypatch):
    monkeypatch.setenv("MODEL_PATH", str(artifacts["model_ab_path"]))
    api.reset_service()
    yield TestClient(api.app)
    api.reset_service()


@pytest.fixture
def client_without_model(tmp_path, monkeypatch):
    monkeypatch.setenv("MODEL_PATH", str(tmp_path / "missing.joblib"))
    api.reset_service()
    yield TestClient(api.app)
    api.reset_service()


def test_health_with_model(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "model_loaded": True}


def test_health_without_model(client_without_model):
    response = client_without_model.get("/health")
    assert response.status_code == 200
    assert response.json()["model_loaded"] is False


def test_predict_returns_valid_prediction(client, artifacts):
    response = client.post("/predict", json=SAMPLE)
    assert response.status_code == 200
    body = response.json()
    assert body["prediction"] in (0, 1)
    assert 0.0 <= body["probability"] <= 1.0
    expected = ModelService.load(artifacts["model_ab_path"]).predict([SAMPLE["x1"], SAMPLE["x2"]])
    assert body["prediction"] == expected["prediction"]


def test_predict_rejects_invalid_input(client):
    response = client.post("/predict", json={"x1": "abc"})
    assert response.status_code == 422


def test_predict_without_model_returns_503(client_without_model):
    response = client_without_model.post("/predict", json=SAMPLE)
    assert response.status_code == 503
