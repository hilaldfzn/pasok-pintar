from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Database — SQLite fallback keeps local dev running before Supabase exists.
    database_url: str = "sqlite:///./dev.db"

    # Auth
    jwt_secret: str = "dev-secret-do-not-use-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7

    # CORS — comma-separated allowlist, never "*"
    cors_origins: str = "http://localhost:3000"

    # Pipeline
    enable_scheduler: bool = False
    openweather_api_key: str = ""
    news_api_key: str = ""
    redis_url: str = ""

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
