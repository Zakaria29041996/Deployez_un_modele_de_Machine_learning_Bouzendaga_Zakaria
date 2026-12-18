from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.db_models import Prediction, PredictionRequest
from app.model_service import ModelService
from app.schemas import BuildingFeatures, PredictionResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Seattle Building Energy Prediction API",
    description="API de prédiction de la consommation annuelle d’un bâtiment non résidentiel.",
    version="0.1.0",
    lifespan=lifespan,
)

model_service = ModelService()


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": True}


@app.post("/predict", response_model=PredictionResponse)
def predict(features: BuildingFeatures, db: Session = Depends(get_db)):
    request = PredictionRequest(features=features.model_dump())
    db.add(request)
    db.flush()

    prediction_value = model_service.predict(features.model_dump())

    prediction = Prediction(
        request_id=request.id,
        predicted_site_energy_kbtu=prediction_value,
    )
    db.add(prediction)
    db.commit()

    return PredictionResponse(
        request_id=request.id,
        predicted_site_energy_kbtu=prediction_value,
    )
