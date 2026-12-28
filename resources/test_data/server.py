"""Users, tokens and hostile input for the Test Runner server."""

import base64
import json
from typing import Final

from resources.names import EnvironmentVariable, ServerPath
from utilities.types.json import Json
from utilities.types.server import ServerRequest

ISSUER: Final = "https://project.example/auth/v1"
AUDIENCE: Final = "authenticated"
OWNER: Final = "11111111-1111-4111-8111-111111111111"
STRANGER: Final = "22222222-2222-4222-8222-222222222222"
ADDRESS_HEADER: Final = "x-visitor-address"

SETTINGS: Final[dict[str, str]] = {
    EnvironmentVariable.DATABASE_URL: "postgresql://user@database.example/app",
    EnvironmentVariable.SUPABASE_URL: "https://project.example",
    EnvironmentVariable.SUPABASE_KEY: "sb_publishable_made-up",
    EnvironmentVariable.OWNER_ID: OWNER,
}

SITE_TEXT: Final = "<title>Test Runner</title>"
OUTSIDE_FILE: Final = "outside.txt"

LOCAL_DATABASES: Final = (
    "postgresql://user@localhost/app",
    "postgresql://user@127.0.0.1:5432/app",
)
OTHER_DATABASES: Final = (
    "postgresql://user@database.example/app",
    "postgresql://user@localhost,database.example/app",
    "postgresql://user@localhost/app?hostaddr=203.0.113.5",
    "postgresql://user@localhost/app?host=database.example",
    "postgresql:///app",
    "not an address",
)

TITLE: Final = "Search returns only matches"
NEW_TITLE: Final = "Search returns every match"
CASE: Final[dict[str, Json]] = {
    "title": TITLE,
    "site": "toolshop",
    "page": "made-up",
    "level": "api",
    "tags": ["smoke"],
    "steps": [{"action": "Search", "expected": "Only matches"}],
}
BUG: Final[dict[str, Json]] = {
    "title": "Results are replaced",
    "site": "toolshop",
    "page": "made-up",
    "severity": "high",
    "test_cases": ["TC-0001"],
}
HOSTILE_TEXTS: Final = (
    "'); DROP TABLE test_runner.records; --",
    "' OR '1'='1",
    "%",
    "_",
    "%(kind)s",
    "<script>alert(1)</script>",
)
# Each one replaces fields of a valid test case, and must be refused.
INVALID_FIELDS: Final[tuple[dict[str, Json], ...]] = (
    {"title": ""},
    {"title": "x" * 201},
    {"title": "null \x00 byte"},
    {"description": "x" * 4001},
    {"site": "unknown"},
    {"page": "../home"},
    {"tags": ["<b>"]},
    {"tags": ["a"] * 21},
    {"steps": [{"action": "a", "expected": "b"}] * 51},
    {"requirements": ["javascript:alert(1)"]},
    {"automation_plan": "automated"},
    {"linked_test": "tests/api/test_products.py"},
    {"id": "TC-0001"},
    {"title": {"$gt": ""}},
)
WRITES: Final = (
    ServerRequest(method="POST", path=ServerPath.CASES, data=CASE),
    ServerRequest(
        method="PUT", path=f"{ServerPath.CASES}/TC-0001", data={"version": 1, "content": CASE}
    ),
    ServerRequest(method="POST", path=ServerPath.BUGS, data=BUG),
    ServerRequest(
        method="PUT", path=f"{ServerPath.BUGS}/BUG-0001", data={"version": 1, "content": BUG}
    ),
)
INVALID_SEARCHES: Final[tuple[dict[str, str | int], ...]] = (
    {"page": 0},
    {"page": 1001},
    {"search": "x" * 101},
    {"search": "\x00"},
    {"level": "unknown"},
    {"tag": "a'b"},
)


def unsigned_token(user_id: str) -> str:
    """Return a token that claims to need no signature."""
    parts = (
        {"alg": "none", "typ": "JWT", "kid": "local"},
        {"sub": user_id, "iss": ISSUER, "aud": AUDIENCE, "iat": 0, "exp": 9_999_999_999},
    )
    encoded = [
        base64.urlsafe_b64encode(json.dumps(part).encode()).decode().rstrip("=") for part in parts
    ]
    return ".".join([*encoded, ""])
