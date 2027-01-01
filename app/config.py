from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "dev"
    model_path: str = "elasticnet_energy_model.joblib"
    database_url: str = (
        "postgresql+psycopg://energy_app:change-me@localhost:5432/energy"
    )


settings = Settings()
