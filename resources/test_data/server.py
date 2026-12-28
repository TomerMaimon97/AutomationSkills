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
VISITOR: Final = "203.0.113.5"
# Nothing listens on port 1.
CLOSED_DATABASE: Final = "postgresql://made-up@127.0.0.1:1/made-up"
DATABASE_PROBLEM: Final = "OperationalError"
UPLOAD_TOKEN: Final = "made-up-" * 5

SETTINGS: Final[dict[str, str]] = {
    EnvironmentVariable.DATABASE_URL: "postgresql://user@database.example/app",
    EnvironmentVariable.SUPABASE_URL: "https://project.example",
    EnvironmentVariable.SUPABASE_KEY: "sb_publishable_made-up",
    EnvironmentVariable.OWNER_ID: OWNER,
    EnvironmentVariable.UPLOAD_TOKEN: UPLOAD_TOKEN,
}

# The fixture that uses these takes them back after each test.
# Tests have only the rights that the server has online.
BE_THE_SERVER: Final = "SET LOCAL ROLE test_runner_server"
NOT_ALLOWED: Final = "permission denied|must be owner"
BEYOND_THE_SERVER: Final = (
    "DELETE FROM test_runner.records",
    "DELETE FROM test_runner.runs",
    "UPDATE test_runner.record_versions SET author = 'a'",
    "UPDATE test_runner.run_results SET content = '{}'",
    "TRUNCATE test_runner.assistant_questions",
    "DROP TABLE test_runner.records",
    "SELECT number FROM test_runner.schema_changes",
    "CREATE TABLE test_runner.more (id integer)",
)
EMPTY_TABLES: Final = (
    "DELETE FROM test_runner.assistant_answers",
    "DELETE FROM test_runner.assistant_questions",
    "DELETE FROM test_runner.run_results",
    "DELETE FROM test_runner.runs",
    "DELETE FROM test_runner.record_versions",
    "DELETE FROM test_runner.records",
)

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
    "source": "api",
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
MARKUP_ERROR: Final = "expected 200, got <img src=x onerror=\"document.title='run'\">"
RESULT: Final[dict[str, Json]] = {
    "test": "tests/ui/saucedemo/test_login_page.py::test_made_up",
    "status": "passed",
    "duration_ms": 1200,
}
RUN: Final[dict[str, Json]] = {
    "site": "saucedemo",
    "environment": "prod",
    "commit": "a" * 40,
    "started_at": "2026-01-01T10:00:00Z",
    "finished_at": "2026-01-01T10:01:00Z",
    "results": [
        RESULT,
        {**RESULT, "status": "known_defect", "bug_id": "HOME-DEFECT-01"},
        {
            **RESULT,
            "status": "failed",
            "case_id": "TC-9999",
            "message": MARKUP_ERROR,
            "steps": [{"name": "Open the page", "status": "failed"}],
        },
    ],
}
INVALID_RUN_FIELDS: Final[tuple[dict[str, Json], ...]] = (
    {"site": "unknown"},
    {"environment": "home"},
    {"commit": "main; rm -rf"},
    {"started_at": "2026-01-01T10:00:00"},
    {"started_at": "9999-12-31T23:59:59-12:00"},
    {"results": []},
    {"results": [RESULT] * 2001},
    {"results": [{**RESULT, "status": "unknown"}]},
    {"results": [{**RESULT, "test": "../../etc/passwd"}]},
    {"results": [{**RESULT, "duration_ms": -1}]},
    {"results": [{**RESULT, "message": "x" * 4001}]},
    {"results": [{**RESULT, "message": "null \x00 byte"}]},
    {"results": [{**RESULT, "case_id": "<b>"}]},
    {"results": [{**RESULT, "trace": "not wanted"}]},
    {"extra": 1},
)
INVALID_RUN_SEARCHES: Final[tuple[dict[str, str | int], ...]] = (
    {"site": "unknown"},
    {"environment": "' OR 1=1"},
    {"page": 0},
    {"page": 1001},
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
    ServerRequest(method="POST", path=ServerPath.RUNS, data=RUN),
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
