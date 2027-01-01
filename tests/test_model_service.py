from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pytest

from app.model_service import ModelService


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = PROJECT_ROOT / "data" / "raw" / "2016_Building_Energy_Benchmarking.csv"


def test_model_service_inverse_log_transform(monkeypatch):
    class FakePipeline:
        def predict(self, frame):
            assert list(frame.columns)[:3] == [
                "Neighborhood",
                "NumberofBuildings",
                "LargestPropertyUseType",
            ]
            return np.array([np.log1p(1_000_000)])

    artifact = {
        "pipeline": FakePipeline(),
        "feature_columns": [
            "Neighborhood",
            "NumberofBuildings",
            "LargestPropertyUseType",
        ],
    }
    monkeypatch.setattr(joblib, "load", lambda path: artifact)

    service = ModelService(PROJECT_ROOT / "unused.joblib")
    prediction = service.predict({
        "Neighborhood": "BALLARD",
        "NumberofBuildings": 1,
        "LargestPropertyUseType": "Office",
    })

    assert prediction == pytest.approx(1_000_000, rel=1e-9)


def test_recorded_cross_validation_score_is_above_threshold():
    artifact = joblib.load(PROJECT_ROOT / "elasticnet_energy_model.joblib")

    assert artifact["cv_r2"] >= 0.70


def test_real_dataset_rows_produce_finite_positive_predictions():
    df = pd.read_csv(DATASET_PATH).head(20)

    def count_usage(value):
        if pd.isna(value):
            return 0
        usages = [
            item.strip()
            for item in str(value).split(",")
            if item.strip() and item.strip().lower() != "parking"
        ]
        return max(len(usages), 1)

    features = pd.DataFrame({
        "Neighborhood": df["Neighborhood"].fillna("UNKNOWN").astype(str).str.strip().str.upper(),
        "NumberofBuildings": pd.to_numeric(df["NumberofBuildings"], errors="coerce").fillna(1).clip(lower=0),
        "LargestPropertyUseType": df["LargestPropertyUseType"].fillna("Unknown").astype(str),
        "SecondLargestPropertyUseType": df["SecondLargestPropertyUseType"].fillna("Aucun").astype(str),
        "SecondLargestPropertyUseTypeGFA": pd.to_numeric(df["SecondLargestPropertyUseTypeGFA"], errors="coerce").fillna(0).clip(lower=0),
        "ThirdLargestPropertyUseType": df["ThirdLargestPropertyUseType"].fillna("Aucun").astype(str),
        "ThirdLargestPropertyUseTypeGFA": pd.to_numeric(df["ThirdLargestPropertyUseTypeGFA"], errors="coerce").fillna(0).clip(lower=0),
        "nb_usages": df["ListOfAllPropertyUseTypes"].apply(count_usage),
        "has_gas": (pd.to_numeric(df["NaturalGas(kBtu)"], errors="coerce").fillna(0) > 0).astype(int),
        "has_steam": (pd.to_numeric(df["SteamUse(kBtu)"], errors="coerce").fillna(0) > 0).astype(int),
        "AgeBatiment": 2026 - pd.to_numeric(df["YearBuilt"], errors="coerce").fillna(2026).clip(lower=1850),
        "SurfaceParEtage": pd.to_numeric(df["PropertyGFABuilding(s)"], errors="coerce").fillna(0)
            / pd.to_numeric(df["NumberofFloors"], errors="coerce").replace(0, np.nan),
        "RatioParking": pd.to_numeric(df["PropertyGFAParking"], errors="coerce").fillna(0)
            / pd.to_numeric(df["PropertyGFATotal"], errors="coerce").replace(0, np.nan),
        "RatioUsagePrincipal": pd.to_numeric(df["LargestPropertyUseTypeGFA"], errors="coerce").fillna(0)
            / pd.to_numeric(df["PropertyGFATotal"], errors="coerce").replace(0, np.nan),
        "LogSurface": np.log1p(pd.to_numeric(df["PropertyGFATotal"], errors="coerce").fillna(0).clip(lower=0)),
    }).replace([np.inf, -np.inf], 0).fillna(0)

    artifact = joblib.load(PROJECT_ROOT / "elasticnet_energy_model.joblib")
    predictions_log = artifact["pipeline"].predict(features)
    predictions_kbtu = np.expm1(predictions_log)

    assert len(predictions_kbtu) == 20
    assert np.isfinite(predictions_kbtu).all()
    assert (predictions_kbtu >= 0).all()
