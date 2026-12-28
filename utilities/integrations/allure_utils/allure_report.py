"""Allure integration: the steps and data in the report.

Reports are public, so attach data only through this module.
"""

import json
import re
from contextlib import AbstractContextManager
from pathlib import Path

import allure

from resources.names import ENCODING, HIDDEN_VALUE, SECRET_WORDS, FileName, ReportField
from src.shared.types.environment import Environment
from utilities.types.json import Json


class AllureReport:
    """Writes to the Allure report, and keeps secrets out of it."""

    _secret = re.compile("|".join(SECRET_WORDS), re.IGNORECASE)

    # A secret-looking name and its value, a login token, and a password in an address.
    _secret_in_text = re.compile(
        r"""(?P<name>[\w-]*(?:"""
        + "|".join(word.strip("^$") for word in SECRET_WORDS)
        + r""")[\w-]*["']*\s*[:=]\s*)(?:"[^"]*"|'[^']*'|(?:Bearer\s+)?[^\s,;&}]+)"""
        r"""|Bearer\s+\S+|eyJ[\w-]+\.[\w-]+\.[\w-]*|(?<=://)[^\s/@]+:[^\s/@]+(?=@)""",
        re.IGNORECASE,
    )

    @classmethod
    def hide_secrets_in_text(cls, text: str) -> str:
        """Return a text without the values that follow secret-looking names."""
        return cls._secret_in_text.sub(lambda found: (found["name"] or "") + HIDDEN_VALUE, text)

    @classmethod
    def hide_secrets(cls, data: Json) -> Json:
        """Return a copy with the values of secret-looking keys replaced."""
        if isinstance(data, dict):
            return {
                key: HIDDEN_VALUE if cls._secret.search(key) else cls.hide_secrets(value)
                for key, value in data.items()
            }
        if isinstance(data, list):
            return [cls.hide_secrets(item) for item in data]
        return data

    @staticmethod
    def step(name: str) -> AbstractContextManager[object]:
        """Show what happens inside the ``with`` block as one step of the report."""
        return allure.step(name)

    def attach_json(self, name: str, data: Json) -> None:
        """Attach data to the current test, with secrets hidden."""
        allure.attach(
            json.dumps(self.hide_secrets(data), indent=2, ensure_ascii=False),
            name=name,
            attachment_type=allure.attachment_type.JSON,
        )

    def write_environment(
        self, results: Path, environment: Environment, commit: str | None = None
    ) -> None:
        """Record which site, environment and version of our code a report belongs to."""
        details = {
            ReportField.SITE: environment.site,
            ReportField.ENVIRONMENT: environment.name,
            ReportField.STATUS: environment.label,
            ReportField.UI: environment.ui_url,
            ReportField.API: environment.api_url,
            ReportField.COMMIT: commit,
        }
        results.mkdir(parents=True, exist_ok=True)
        (results / FileName.ALLURE_ENVIRONMENT).write_text(
            "".join(f"{key}={value}\n" for key, value in details.items() if value is not None),
            encoding=ENCODING,
        )
