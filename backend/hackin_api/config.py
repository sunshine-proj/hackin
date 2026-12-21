"""Application settings, read from HACKIN_* environment variables."""

from pathlib import Path
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="HACKIN_")

    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    db_host: str = "db"
    db_port: int = 5432
    db_name: str = "hackin"
    db_user: str = "hackin"
    db_password: SecretStr

    challenges_dir: Path = Path("/app/challenges")

    engine_url: str = "http://challenge-engine:8001"

    @property
    def database_url(self) -> URL:
        return URL.create(
            "postgresql+psycopg",
            username=self.db_user,
            password=self.db_password.get_secret_value(),
            host=self.db_host,
            port=self.db_port,
            database=self.db_name,
        )
