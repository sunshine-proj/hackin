"""Service settings, read from HACKIN_* environment variables."""

from ipaddress import IPv4Network
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="HACKIN_")

    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    challenges_dir: Path = Path("/app/challenges")
    routes_dir: Path = Path("/routes")
    # Separates the resources of several Hackin platforms on one Docker host.
    platform: str = "hackin"
    lab_subnet_pool: IPv4Network = IPv4Network("10.213.0.0/16")
