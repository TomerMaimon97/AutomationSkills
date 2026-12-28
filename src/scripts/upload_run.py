"""Send the results of the last test run to Test Runner.

``uv run python -m src.scripts.upload_run [address] [folder]``. Without an address it goes to
the local site. Any other needs UPLOAD_TOKEN.
"""

import json
import os
import sys
from http.client import HTTPConnection, HTTPSConnection
from pathlib import Path
from typing import Final
from urllib.parse import urlsplit

from pydantic import TypeAdapter

from resources.messages import ScriptMessage, ServerMessage
from resources.names import LOCAL_HOSTS, EnvironmentVariable, ServerPath
from src.scripts.case_scanner import CaseScanner
from src.scripts.run_reader import RunReader
from test_runner.server.types.runs_page import RunContent

# Not "localhost", for which Windows first tries another address for two seconds.
LOCAL_SITE: Final = "http://127.0.0.1:8000"
RESULTS: Final = Path("artifacts/allure-results")
SECONDS: Final = 60


class RunUploader:
    """Sends runs to one address. It does not follow redirects, which could leak the token.

    Raises:
        ValueError: If the token would travel unencrypted.
    """

    def __init__(self, address: str) -> None:
        parts = urlsplit(address)
        self.address = address.rstrip("/")
        self.is_local = parts.hostname in LOCAL_HOSTS
        self._is_encrypted = parts.scheme == "https"
        self._host = parts.netloc
        if not self._is_encrypted and not (self.is_local and parts.scheme == "http"):
            raise ValueError(ScriptMessage.UNSAFE_ADDRESS.format(address=address))

    def send(self, run: RunContent, token: str) -> int:
        """Store a run, and return its ID.

        Raises:
            ValueError: If the server refuses it.
        """
        content = TypeAdapter(RunContent).dump_json(run, exclude_defaults=True)
        answer = self._post(ServerPath.RUNS, content, token)
        return int(answer["id"])

    def local_token(self) -> str:
        """Sign in to the local site, which needs no account."""
        return str(self._post(ServerPath.LOCAL_SIGN_IN)["token"])

    def _post(self, path: str, content: bytes = b"", token: str = "") -> dict[str, str]:
        kind = HTTPSConnection if self._is_encrypted else HTTPConnection
        connection = kind(self._host, timeout=SECONDS)
        headers = {"Content-Type": "application/json", "Authorization": f"Bearer {token}"}
        connection.request("POST", path, content, headers)
        answer = connection.getresponse()
        text = answer.read().decode()
        if answer.status not in (200, 201):
            raise ValueError(ScriptMessage.NOT_UPLOADED.format(status=answer.status, detail=text))
        result: dict[str, str] = json.loads(text)
        return result


if __name__ == "__main__":
    arguments = dict(enumerate(sys.argv[1:]))
    tests = {test: case for case, test in CaseScanner().tests().items()}
    try:
        uploader = RunUploader(arguments.get(0, LOCAL_SITE))
        finished = RunReader(Path(arguments.get(1, RESULTS)), tests).read()
        name = EnvironmentVariable.UPLOAD_TOKEN
        secret = uploader.local_token() if uploader.is_local else os.environ.get(name)
        if not secret:
            sys.exit(ServerMessage.MISSING.format(name=name))
        run_id = uploader.send(finished, secret)
    except (OSError, ValueError) as error:
        sys.exit(str(error))
    print(ScriptMessage.UPLOADED.format(id=run_id, address=uploader.address))
