"""Allure results, shortened from real ones, with secrets planted in them."""

import platform
from pathlib import Path
from typing import Final

from resources.test_data.server import unsigned_token
from utilities.types.json import Json

TEST: Final = "tests/api/toolshop/test_users_page.py::test_made_up"
CASE_ID: Final = "TC-9999"
COMMIT: Final = "b" * 40
ENVIRONMENT_FILE: Final = f"Site=toolshop\nEnvironment=preprod\nCommit={COMMIT}\n"
# In milliseconds since 1970.
START: Final = 1_800_000_000_000
PASSED: Final[dict[str, Json]] = {
    "fullName": "tests.api.toolshop.test_users_page#test_made_up",
    "status": "passed",
    "start": START,
    "stop": START + 1500,
    "steps": [{"name": "Open the page", "status": "passed", "start": START, "stop": START + 1000}],
    "labels": [{"name": "host", "value": "a-computer"}],
}
KNOWN_DEFECT_MESSAGE: Final = (
    "XFAIL LOGIN-DEFECT-04: expected 200, got 423\n\n"
    "_pytest.outcomes.XFailed: LOGIN-DEFECT-04: expected 200, got 423"
)
_LOGIN_TOKEN: Final = unsigned_token("somebody")
_ROOT: Final = Path(__file__).resolve().parents[2]
PLANTED_SECRETS: Final = (
    "plantedPassword",
    "plantedToken",
    "plantedCookie",
    _LOGIN_TOKEN.split(".")[1],
    "plantedDatabase",
    str(_ROOT),
    str(Path.home()),
    platform.node(),
)
SECRET_MESSAGE: Final = "\n".join(
    (
        'expected 200, got 401 from http://localhost: {"password": "plantedPassword"}',
        "access_token=plantedToken&x=1 Authorization: Bearer plantedToken",
        "Set-Cookie: plantedCookie",
        f"header {_LOGIN_TOKEN}",
        "postgresql://user:plantedDatabase@db.example/app",
        f'File "{_ROOT / "tests" / "api" / "test_x.py"}"',
        f"and {Path.home() / 'notes.txt'} on {platform.node()}",
    )
)
PLAIN_ADDRESSES: Final = (
    "http://example.com",
    "http://localhost.example.com",
    "http://localhost@example.com",
    "ftp://localhost",
    "example.com",
)
# Whether an address that may be used is on this computer.
SAFE_ADDRESSES: Final = {
    "https://example.com": False,
    "https://localhost": True,
    "http://127.0.0.1:8000/": True,
}
