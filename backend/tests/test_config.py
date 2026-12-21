import pytest
from pydantic import ValidationError

from hackin_api.config import Settings


def test_database_password_is_required(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("HACKIN_DB_PASSWORD", raising=False)

    with pytest.raises(ValidationError):
        Settings()


def test_password_is_escaped_in_the_url_and_hidden_in_output(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("HACKIN_DB_PASSWORD", "p@ss/word")
    monkeypatch.setenv("HACKIN_DB_HOST", "db")

    settings = Settings()

    assert "p%40ss%2Fword@db" in settings.database_url.render_as_string(hide_password=False)
    assert "p@ss/word" not in repr(settings)
