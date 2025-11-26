from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Transaction Risk Scoring Service"
    environment: str = "local"
    api_key: str = "local-dev-key"
    rate_limit_per_minute: int = 60

    high_risk_countries: str = "IR,KP,SY"
    high_risk_merchants: str = "crypto_exchange,gambling"

    class Config:
        env_prefix = "TRS_"
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    return Settings()
