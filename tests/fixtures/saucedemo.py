"""Fixtures for the SauceDemo pages."""

import pytest

from resources.test_data.saucedemo.login_page import STANDARD_USER
from tests.fixtures.saucedemo_manager import SauceDemoManager
from utilities.verifications.verify import Verify


@pytest.fixture
def sauce(request: pytest.FixtureRequest) -> SauceDemoManager:
    """Return everything of SauceDemo."""
    return SauceDemoManager(request)


@pytest.fixture
def sauce_signed_in(sauce: SauceDemoManager) -> None:
    """Sign in as the standard user, which opens the product list."""
    sauce.ui.login.open()
    sauce.ui.login.sign_in(STANDARD_USER)
    Verify.page(sauce.ui.page).is_at(sauce.ui.inventory.path)
