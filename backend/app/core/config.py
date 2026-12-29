from typing import Literal

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError


class Settings(BaseSettings):
    """Read from environment variables, falling back to a local .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        hide_input_in_errors=True,  # a rejected URL may contain a password
    )

    environment: Literal["local", "test", "production"] = "local"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    # No default: a missing database URL should stop startup, not surprise you later.
    # SecretStr keeps the password out of logs and tracebacks.
    database_url: SecretStr

    @field_validator("database_url")
    @classmethod
    def require_psycopg_url(cls, value: SecretStr) -> SecretStr:
        try:
            driver = make_url(value.get_secret_value()).drivername
        except ArgumentError:
            raise ValueError("must be a valid database URL") from None
        if driver != "postgresql+psycopg":
            raise ValueError("must start with postgresql+psycopg://")
        return value


def load_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]  # values come from the environment
