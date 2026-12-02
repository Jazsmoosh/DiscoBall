from __future__ import annotations

import base64
import json
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

from discoball.ui import Handler


def test_dashboard_authentication_and_health() -> None:
    class ProtectedHandler(Handler):
        auth_token = "private-test-token"

    server = ThreadingHTTPServer(("127.0.0.1", 0), ProtectedHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        base = f"http://127.0.0.1:{server.server_port}"

        with urllib.request.urlopen(base + "/healthz", timeout=2) as response:
            assert json.load(response)["ok"] is True

        for path in ["/", "/api/status"]:
            try:
                urllib.request.urlopen(base + path, timeout=2)
                assert False, "Unauthenticated request succeeded"
            except urllib.error.HTTPError as error:
                assert error.code == 401

        token = base64.b64encode(b"discoball:private-test-token").decode("ascii")
        request = urllib.request.Request(
            base + "/api/status",
            headers={"Authorization": "Basic " + token},
        )
        with urllib.request.urlopen(request, timeout=2) as response:
            assert response.status == 200
            assert "phase" in json.load(response)
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)


def test_unprotected_mode_stays_compatible() -> None:
    class UnprotectedHandler(Handler):
        auth_token = None

    server = ThreadingHTTPServer(("127.0.0.1", 0), UnprotectedHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with urllib.request.urlopen(
            f"http://127.0.0.1:{server.server_port}/api/status", timeout=2
        ) as response:
            assert response.status == 200
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)
