"""Tests for the Allure integration."""

from pathlib import Path

from resources.names import ENCODING, FileName, ReportField
from resources.test_data.reports import SECRETS_HIDDEN, WITH_SECRETS
from resources.test_data.shop import SHOP
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.verifications import ValueVerifier


def test_hides_secrets_at_any_depth() -> None:
    ValueVerifier(AllureReport.hide_secrets(WITH_SECRETS)).equals(SECRETS_HIDDEN)


def test_writes_the_target_into_the_report(tmp_path: Path) -> None:
    AllureReport().write_environment(tmp_path, SHOP)

    text = (tmp_path / FileName.ALLURE_ENVIRONMENT).read_text(encoding=ENCODING)
    fields = dict(line.split("=", maxsplit=1) for line in text.splitlines())
    ValueVerifier(fields).equals(
        {
            ReportField.SITE: SHOP.site,
            ReportField.ENVIRONMENT: SHOP.name,
            ReportField.STATUS: SHOP.label,
            ReportField.UI: SHOP.ui_url,
        }
    )
