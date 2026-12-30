"""Allure integration: the steps and data in the report.

Reports are public, so attach data only through this module.
"""

import json
from contextlib import AbstractContextManager
from pathlib import Path

import allure

from resources.names import ENCODING, FileName, ReportField
from src.shared.types.environment import Environment
from utilities.logger import Logger
from utilities.security.secret_hider import SecretHider
from utilities.types.json import Json


class AllureReport:
    """Writes to the Allure report, and keeps secrets out of it."""

    @staticmethod
    def step(name: str) -> AbstractContextManager[object]:
        """Show what happens inside the ``with`` block as one step of the report, and in the log."""
        Logger.info(name)
        return allure.step(name)

    def attach_json(self, name: str, data: Json) -> None:
        """Attach data to the current test, with secrets hidden."""
        allure.attach(
            json.dumps(SecretHider.hide(data), indent=2, ensure_ascii=False),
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
