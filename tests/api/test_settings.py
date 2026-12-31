"""The API must not start with missing or wrong settings."""

import pytest

from services.api.core.config import Settings, load_settings


@pytest.fixture(autouse=True)
def ignore_the_real_env_file(monkeypatch):
    monkeypatch.setitem(Settings.model_config, "env_file", None)


def test_the_test_settings_are_valid():
    assert load_settings().access_token_expire_minutes == 30


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("DATABASE_URL", ""),
        ("JWT_SECRET", ""),
        ("ACCESS_TOKEN_EXPIRE_MINUTES", ""),
        ("ACCESS_TOKEN_EXPIRE_MINUTES", "0"),
        ("ACCESS_TOKEN_EXPIRE_MINUTES", "soon"),
    ],
)
def test_a_wrong_setting_is_named_and_no_value_is_shown(monkeypatch, name, value):
    monkeypatch.setenv("JWT_SECRET", "must-stay-hidden")
    monkeypatch.setenv(name, value)
    with pytest.raises(RuntimeError) as error:
        load_settings()
    assert name in str(error.value)
    assert "must-stay-hidden" not in str(error.value)


def test_secrets_are_hidden_when_printed(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "must-stay-hidden")
    assert "must-stay-hidden" not in repr(load_settings())
