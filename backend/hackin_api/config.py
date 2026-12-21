"""Application settings, read from HACKIN_* environment variables."""

from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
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

    # Port on this computer where the lab proxy listens, used to build lab addresses.
    labs_port: int = 8481
    max_instances: int = Field(default=4, ge=1)
    max_instances_per_player: int = Field(default=2, ge=1)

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
