"""Allure integration: what gets attached to the report.

Reports are public, so attach data only through this module.
"""

import json
import re
from pathlib import Path

import allure

from src.shared.settings import Environment

type Json = dict[str, Json] | list[Json] | str | int | float | bool | None

_SECRET = re.compile(r"password|secret|token|authorization|cookie|cvv|card_number", re.IGNORECASE)


def hide_secrets(data: Json) -> Json:
    """Return a copy with the values of secret-looking keys replaced."""
    if isinstance(data, dict):
        return {
            key: "***" if _SECRET.search(key) else hide_secrets(value)
            for key, value in data.items()
        }
    if isinstance(data, list):
        return [hide_secrets(item) for item in data]
    return data


def attach_json(name: str, data: Json) -> None:
    """Attach data to the current test, with secrets hidden."""
    allure.attach(
        json.dumps(hide_secrets(data), indent=2, ensure_ascii=False),
        name=name,
        attachment_type=allure.attachment_type.JSON,
    )


def write_environment(results: Path, environment: Environment) -> None:
    """Record which site and environment a report belongs to."""
    details = {
        "Site": environment.site,
        "Environment": environment.name,
        "Status": environment.label,
        "UI": environment.ui_url,
        "API": environment.api_url,
    }
    results.mkdir(parents=True, exist_ok=True)
    (results / "environment.properties").write_text(
        "".join(f"{key}={value}\n" for key, value in details.items() if value is not None),
        encoding="utf-8",
    )
