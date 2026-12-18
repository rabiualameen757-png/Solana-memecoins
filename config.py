from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    solana_rpc_http_url: str
    solana_rpc_ws_url: str
    database_url: str = "postgresql://bot:bot@localhost:5432/bot"
    redis_url: str = "redis://localhost:6379/0"

    trading_mode: str = "paper"  # live trading is not implemented in this phase

    # Ignore events whose on-chain block time is older than this (e.g. after a reconnect backlog).
    max_event_age_seconds: int = 120
    rpc_concurrency: int = 4
    queue_size: int = 1000
    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    return Settings()
