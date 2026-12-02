from __future__ import annotations

import logging

import requests

from discoball.models import TitleGuess
from discoball.providers.omdb import OMDbProvider


def test_omdb_request_exception_does_not_log_key(monkeypatch, caplog) -> None:
    key = "TOP_SECRET_OMDB_KEY"
    provider = OMDbProvider(key)
    message = f"https://www.omdbapi.com/?apikey={key}&s=Example"

    def fail(*args, **kwargs):
        raise requests.ConnectionError(message)

    monkeypatch.setattr("discoball.providers.omdb.requests.get", fail)

    with caplog.at_level(logging.WARNING, logger="discoball"):
        assert provider.search(TitleGuess(query="Example")) == []

    assert key not in caplog.text
    assert "ConnectionError" in caplog.text
