from fastapi import FastAPI

from app.model_service import ModelService
from app.schemas import BuildingFeatures, PredictionResponse


app = FastAPI(
    title="Seattle Building Energy Prediction API",
    description="API de prédiction de la consommation annuelle d’un bâtiment non résidentiel.",
    version="0.1.0",
)

model_service = ModelService()


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": True}


@app.post("/predict", response_model=PredictionResponse)
def predict(features: BuildingFeatures):
    prediction = model_service.predict(features.model_dump())
    return PredictionResponse(predicted_site_energy_kbtu=prediction)
