from pathlib import Path

import joblib
import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MODEL_PATH = PROJECT_ROOT / "elasticnet_energy_model.joblib"


class ModelService:
    def __init__(self, model_path: Path = DEFAULT_MODEL_PATH) -> None:
        self.artifact = joblib.load(model_path)
        self.pipeline = self.artifact["pipeline"]
        self.feature_columns = self.artifact["feature_columns"]

    def predict(self, features: dict) -> float:
        input_frame = pd.DataFrame([features], columns=self.feature_columns)
        prediction_log = float(self.pipeline.predict(input_frame)[0])
        prediction_kbtu = float(np.expm1(prediction_log))
        return max(prediction_kbtu, 0.0)
