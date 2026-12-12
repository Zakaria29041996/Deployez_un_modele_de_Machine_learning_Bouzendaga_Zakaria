from pathlib import Path

import joblib
import numpy as np


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = PROJECT_ROOT / "elasticnet_energy_model.joblib"


def test_model_artifact_exists_and_is_loadable():
    artifact = joblib.load(MODEL_PATH)

    assert isinstance(artifact, dict)
    assert "pipeline" in artifact
    assert "feature_columns" in artifact


def test_model_metadata_matches_energy_target():
    artifact = joblib.load(MODEL_PATH)

    assert artifact["target"] == "SiteEnergyUse(kBtu)"
    assert artifact["target_transform"] == "log1p"
    assert artifact["target_inverse_transform"] == "expm1"
    assert len(artifact["feature_columns"]) == 15


def test_log_inverse_transformation_returns_kbtu():
    prediction_log = np.array([14.0])

    prediction_kbtu = np.expm1(prediction_log)

    assert prediction_kbtu.shape == (1,)
    assert prediction_kbtu[0] > 0
