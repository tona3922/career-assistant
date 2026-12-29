import pytest
from pydantic import ValidationError

from app.core.config import Settings


@pytest.mark.parametrize(
    "url", ["not a url", "sqlite:///x.db", "postgresql://u:hunter2@localhost/db"]
)
def test_rejects_unusable_database_urls(url: str) -> None:
    with pytest.raises(ValidationError) as error:
        Settings.model_validate({"database_url": url})
    assert "hunter2" not in str(error.value)


def test_database_password_is_hidden_when_printed() -> None:
    settings = Settings.model_validate(
        {"database_url": "postgresql+psycopg://u:hunter2@localhost/db"}
    )
    assert "hunter2" not in repr(settings)
