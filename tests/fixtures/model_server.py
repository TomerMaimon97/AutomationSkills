"""A stand-in for the AI service on this computer."""

import json
import threading
import time
from collections.abc import Iterator
from contextlib import suppress
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from utilities.types.json import Json


class ModelServer:
    """Answers each model with the status and content that the test chooses, and keeps requests."""

    def __init__(self) -> None:
        self.answers: dict[str, tuple[int, object]] = {}
        self.asked: list[str] = []
        self.delay = 0.0
        self.requests: list[dict[str, Json]] = []
        server = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self) -> None:
                sent = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                model = sent["model"]
                server.asked.append(model)
                server.requests.append(sent)
                status, content = server.answers[model]
                body = (content if isinstance(content, str) else json.dumps(content)).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                # Like the real one, it sends blanks while the model works.
                ready = time.monotonic() + server.delay
                with suppress(ConnectionError):
                    while time.monotonic() < ready:
                        self.wfile.write(b" ")
                        time.sleep(0.1)
                    self.wfile.write(body)

            def log_message(self, *_: object) -> None:
                """Keep the test output clean."""

        self._http = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.address = f"http://127.0.0.1:{self._http.server_port}"
        threading.Thread(target=self._http.serve_forever, daemon=True).start()

    def stop(self) -> None:
        """Stop answering."""
        self._http.shutdown()
        self._http.server_close()


@pytest.fixture
def model_server() -> Iterator[ModelServer]:
    """Start the stand-in for one test."""
    server = ModelServer()
    yield server
    server.stop()
