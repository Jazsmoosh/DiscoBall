import pytest

from discoball.config import Config


@pytest.mark.parametrize(
    ("variable", "value", "expected"),
    [
        ("CHECK_INTERVAL_SECONDS", "0", "CHECK_INTERVAL_SECONDS"),
        ("STABLE_TIME_SECONDS", "-1", "STABLE_TIME_SECONDS"),
        ("MIN_CONFIDENCE", "1.5", "MIN_CONFIDENCE"),
        ("MIN_VIDEO_SIZE_MB", "-3", "MIN_VIDEO_SIZE_MB"),
        ("UI_PORT", "65536", "UI_PORT"),
    ],
)
def test_invalid_settings_rejected(monkeypatch, tmp_path, variable, value, expected):
    monkeypatch.setenv("CONFIG_DIR", str(tmp_path))
    monkeypatch.setenv(variable, value)
    with pytest.raises(ValueError, match=expected):
        Config.from_env()


def test_ui_token_loaded_from_env(monkeypatch, tmp_path):
    monkeypatch.setenv("CONFIG_DIR", str(tmp_path))
    monkeypatch.setenv("UI_AUTH_TOKEN", "private-long-token")
    assert Config.from_env().ui_auth_token == "private-long-token"
