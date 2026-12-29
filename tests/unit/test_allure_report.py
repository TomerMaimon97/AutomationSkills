"""Tests for the Allure integration."""

from pathlib import Path

from resources.names import ENCODING, FileName, ReportField
from resources.test_data.shop import SHOP
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.verifications.verify import Verify


def test_records_the_version_of_our_code(tmp_path: Path) -> None:
    """The report names the commit that was tested."""
    AllureReport().write_environment(tmp_path, SHOP, "abc")

    text = (tmp_path / FileName.ALLURE_ENVIRONMENT).read_text(encoding=ENCODING)
    Verify.items(text.splitlines()).includes(f"{ReportField.COMMIT}=abc")


def test_writes_the_target_into_the_report(tmp_path: Path) -> None:
    """The report names the site and environment that were tested, and nothing it does not know."""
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
