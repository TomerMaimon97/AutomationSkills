"""Penetration tests against the Toolshop product list and search.

The injection tests are intrusive and run only on the private copy; the header test only
reads products, so it is safe anywhere.
"""

import time

import pytest

from resources.messages import Check, SelectionMessage
from resources.names import NOSNIFF, Header
from resources.test_data.toolshop.products_page import (
    HARMLESS_SEARCH,
    INJECTION_PROBES,
    SLEEP_SECONDS,
    TIME_INJECTION,
)
from resources.types.toolshop.products_page import ProductKind
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.integrations.zap_utils.zap_scanner import ZapScanner, ZapUnavailableError
from utilities.verifications.verify import Verify


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0578")
@pytest.mark.parametrize("probe", INJECTION_PROBES, ids=[probe[0] for probe in INJECTION_PROBES])
def test_injection_through_list_parameters_is_treated_as_data(
    toolshop: ToolshopManager, probe: tuple[str, dict[str, str]]
) -> None:
    """Injection in the search, sort, category or page is answered without a crash or a leak."""
    response = toolshop.api.products.list_raw(probe[1])

    Verify.response(response).has_no_server_error().hides_internals()


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0579")
def test_the_search_does_not_leak_through_timing(toolshop: ToolshopManager) -> None:
    """A blind time-based injection does not make the server wait, so the input never reached SQL.

    Flow: warm the search with a harmless term, then time one that would sleep if it ran.
    """
    toolshop.api.products.search(HARMLESS_SEARCH)

    start = time.perf_counter()
    toolshop.api.products.search(TIME_INJECTION)
    elapsed = time.perf_counter() - start

    Verify.value(elapsed < SLEEP_SECONDS, Check.TIMING).equals(True)


@pytest.mark.security
@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0580")
def test_product_answers_carry_protective_headers(toolshop: ToolshopManager) -> None:
    """The product list tells the browser not to guess the content type."""
    response = toolshop.api.products.list_kind(ProductKind.ORDINARY)

    Verify.response(response).has_header(Header.CONTENT_TYPE_OPTIONS, contains=NOSNIFF)


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0581")
def test_a_scan_of_the_shop_finds_no_serious_issue(zap_scanner: ZapScanner) -> None:
    """An OWASP ZAP scan of the private shop finds no alert of medium risk or higher."""
    try:
        scan = zap_scanner.scan()
    except ZapUnavailableError:
        pytest.skip(SelectionMessage.NO_ZAP)

    Verify.value(list(scan.serious()), Check.SERIOUS_ALERTS).equals([])
