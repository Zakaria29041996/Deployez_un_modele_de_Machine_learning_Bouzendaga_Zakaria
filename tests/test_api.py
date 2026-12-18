import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.database import SessionLocal
from app.db_models import Prediction, PredictionRequest
from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


VALID_BUILDING = {
    "Neighborhood": "BALLARD",
    "NumberofBuildings": 1,
    "LargestPropertyUseType": "Office",
    "SecondLargestPropertyUseType": "Aucun",
    "SecondLargestPropertyUseTypeGFA": 0,
    "ThirdLargestPropertyUseType": "Aucun",
    "ThirdLargestPropertyUseTypeGFA": 0,
    "nb_usages": 1,
    "has_gas": 1,
    "has_steam": 0,
    "AgeBatiment": 30,
    "SurfaceParEtage": 50000,
    "RatioParking": 0.1,
    "RatioUsagePrincipal": 1.0,
    "LogSurface": 12.0,
}


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "model_loaded": True}


def test_predict_endpoint(client):
    response = client.post("/predict", json=VALID_BUILDING)

    assert response.status_code == 200
    body = response.json()
    assert body["request_id"] >= 1
    assert body["predicted_site_energy_kbtu"] >= 0

    with SessionLocal() as db:
        request = db.get(PredictionRequest, body["request_id"])
        prediction = db.scalar(
            select(Prediction).where(Prediction.request_id == body["request_id"])
        )

        assert request is not None
        assert request.features["Neighborhood"] == "BALLARD"
        assert prediction is not None
        assert prediction.predicted_site_energy_kbtu == body["predicted_site_energy_kbtu"]


def test_predict_rejects_missing_field(client):
    invalid_building = VALID_BUILDING.copy()
    invalid_building.pop("Neighborhood")

    response = client.post("/predict", json=invalid_building)

    assert response.status_code == 422


def test_predict_rejects_extra_field(client):
    invalid_building = VALID_BUILDING | {"unknown_feature": 123}

    response = client.post("/predict", json=invalid_building)

    assert response.status_code == 422
