"""Tests for the Allure integration."""

from pathlib import Path

import pytest

from resources.names import ENCODING, FileName, ReportField
from resources.test_data.reports import SECRETS_HIDDEN, TEXTS_WITH_SECRETS, WITH_SECRETS
from resources.test_data.shop import SHOP
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.verifications.verify import Verify


def test_hides_secrets_at_any_depth() -> None:
    Verify.value(AllureReport.hide_secrets(WITH_SECRETS)).equals(SECRETS_HIDDEN)


@pytest.mark.parametrize(("text", "hidden"), TEXTS_WITH_SECRETS)
def test_hides_secrets_in_text(text: str, hidden: str) -> None:
    Verify.value(AllureReport.hide_secrets_in_text(text)).equals(hidden)


def test_records_the_version_of_our_code(tmp_path: Path) -> None:
    AllureReport().write_environment(tmp_path, SHOP, "abc")

    text = (tmp_path / FileName.ALLURE_ENVIRONMENT).read_text(encoding=ENCODING)
    Verify.items(text.splitlines()).includes(f"{ReportField.COMMIT}=abc")


def test_writes_the_target_into_the_report(tmp_path: Path) -> None:
    AllureReport().write_environment(tmp_path, SHOP)

    text = (tmp_path / FileName.ALLURE_ENVIRONMENT).read_text(encoding=ENCODING)
    fields = dict(line.split("=", maxsplit=1) for line in text.splitlines())
    Verify.value(fields).equals(
        {
            ReportField.SITE: SHOP.site,
            ReportField.ENVIRONMENT: SHOP.name,
            ReportField.STATUS: SHOP.label,
            ReportField.UI: SHOP.ui_url,
        }
    )
