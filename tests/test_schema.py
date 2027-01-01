import math

import pytest
from pydantic import ValidationError

from app.config import Settings
from app.schemas import BuildingFeatures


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
    "RatioUsagePrincipal": 1,
    "LogSurface": 12,
}


@pytest.mark.parametrize("field", [
    "NumberofBuildings",
    "SecondLargestPropertyUseTypeGFA",
    "ThirdLargestPropertyUseTypeGFA",
    "nb_usages",
    "AgeBatiment",
    "SurfaceParEtage",
    "RatioParking",
    "RatioUsagePrincipal",
    "LogSurface",
])
def test_negative_numeric_fields_are_rejected(field):
    invalid = VALID_BUILDING | {field: -1}

    with pytest.raises(ValidationError):
        BuildingFeatures(**invalid)


@pytest.mark.parametrize("field", ["has_gas", "has_steam"])
def test_binary_fields_reject_values_outside_zero_one(field):
    invalid = VALID_BUILDING | {field: 2}

    with pytest.raises(ValidationError):
        BuildingFeatures(**invalid)


@pytest.mark.parametrize("field", ["AgeBatiment", "LogSurface"])
def test_nan_values_are_rejected(field):
    invalid = VALID_BUILDING | {field: math.nan}

    with pytest.raises(ValidationError):
        BuildingFeatures(**invalid)


def test_empty_string_fields_are_rejected():
    invalid = VALID_BUILDING | {"Neighborhood": "   "}

    with pytest.raises(ValidationError):
        BuildingFeatures(**invalid)


def test_settings_can_be_overridden_without_mutating_defaults():
    settings = Settings(
        _env_file=None,
        app_env="test",
        model_path="custom.joblib",
        database_url="postgresql+psycopg://test:test@localhost/testdb",
    )

    assert settings.app_env == "test"
    assert settings.model_path == "custom.joblib"
    assert "testdb" in settings.database_url
