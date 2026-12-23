from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "DevPulse"
    app_env: str = "development"
    mongo_uri: str = "mongodb://mongo:27017"
    mongo_db_name: str = "devpulse"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    azure_devops_org: str = ""
    azure_devops_pat: str = ""
    sync_enabled: bool = False
    sync_interval_hours: int = 6

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
