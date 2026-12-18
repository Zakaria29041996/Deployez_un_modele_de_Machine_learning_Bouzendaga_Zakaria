from pydantic import BaseModel, ConfigDict, Field


class BuildingFeatures(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    Neighborhood: str = Field(min_length=1)
    NumberofBuildings: float = Field(ge=0)
    LargestPropertyUseType: str = Field(min_length=1)
    SecondLargestPropertyUseType: str = Field(min_length=1)
    SecondLargestPropertyUseTypeGFA: float = Field(ge=0)
    ThirdLargestPropertyUseType: str = Field(min_length=1)
    ThirdLargestPropertyUseTypeGFA: float = Field(ge=0)
    nb_usages: float = Field(ge=0)
    has_gas: int = Field(ge=0, le=1)
    has_steam: int = Field(ge=0, le=1)
    AgeBatiment: float = Field(ge=0)
    SurfaceParEtage: float = Field(ge=0)
    RatioParking: float = Field(ge=0)
    RatioUsagePrincipal: float = Field(ge=0)
    LogSurface: float = Field(ge=0)


class PredictionResponse(BaseModel):
    request_id: int = Field(ge=1)
    predicted_site_energy_kbtu: float = Field(ge=0)
