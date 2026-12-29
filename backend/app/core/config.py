import re
from dataclasses import dataclass
from typing import Literal, Self
from uuid import UUID

from pydantic import SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError


@dataclass(frozen=True)
class JiraConfig:
    site_url: str
    cloud_id: UUID
    email: str
    api_token: SecretStr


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
    # Optional, but only as a set: without them the app works and Jira is off.
    jira_site_url: str | None = None
    jira_cloud_id: UUID | None = None
    jira_email: str | None = None
    jira_api_token: SecretStr | None = None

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

    @field_validator("jira_site_url")
    @classmethod
    def require_jira_cloud_url(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.rstrip("/")
        if not re.fullmatch(r"https://[a-z0-9-]+\.atlassian\.net", value):
            raise ValueError("must look like https://your-site.atlassian.net")
        return value

    @model_validator(mode="after")
    def require_all_jira_settings_or_none(self) -> Self:
        values = (
            self.jira_site_url,
            self.jira_cloud_id,
            self.jira_email,
            self.jira_api_token,
        )
        if any(values) and not all(values):
            raise ValueError(
                "set all of JIRA_SITE_URL, JIRA_CLOUD_ID, JIRA_EMAIL, and "
                "JIRA_API_TOKEN, or none of them"
            )
        return self

    @property
    def jira(self) -> JiraConfig | None:
        if (
            self.jira_site_url
            and self.jira_cloud_id
            and self.jira_email
            and self.jira_api_token
        ):
            return JiraConfig(
                site_url=self.jira_site_url,
                cloud_id=self.jira_cloud_id,
                email=self.jira_email,
                api_token=self.jira_api_token,
            )
        return None


def load_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]  # values come from the environment
