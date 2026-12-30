"""Penetration tests against the Test Runner cases API.

Every test here attacks the running local server, so all are intrusive and run only on the
private copy. The owner token is the local-only token that ``owner`` mints.
"""

import pytest

from resources.messages import Check, SelectionMessage
from resources.names import Header
from resources.test_data.test_runner.cases_page import (
    CASE_INJECTIONS,
    FOREIGN_HOST,
    FOREIGN_ORIGIN,
    HIDDEN_METHOD,
    TRAVERSAL_PATHS,
    TRAVERSAL_SIGN,
    CaseFactory,
)
from src.backend.types.record import OwnerToken, StoredRecord
from tests.fixtures.test_runner_manager import TestRunnerManager
from utilities.integrations.zap_utils.zap_scanner import ZapScanner, ZapUnavailableError
from utilities.verifications.verify import Verify


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0587")
def test_a_token_in_a_cookie_or_url_cannot_change_a_case(
    runner: TestRunnerManager, owner: OwnerToken
) -> None:
    """A valid owner token is accepted only in the Authorization header, not a cookie or the URL.

    Flow: try to create a case with the token in a cookie, then in the address, then search for it.
    """
    new = CaseFactory().build()

    in_cookie = runner.api.cases.create(new, None, {Header.COOKIE: f"access_token={owner.token}"})
    in_url = runner.api.cases.create_with_token_in_url(new, owner.token)

    Verify.response(in_cookie).has_status(401)
    Verify.response(in_url).has_status(401)
    found = runner.api.cases.find(new.title)
    Verify.response(found).has_status(200)
    Verify.items(found.text()).excludes(new.title)


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0588")
def test_a_method_override_or_delete_cannot_change_a_case(
    runner: TestRunnerManager, owner: OwnerToken, stored_case: StoredRecord
) -> None:
    """A write hidden behind a method-override header, and a DELETE, leave the case unchanged.

    Flow: send the override and the DELETE, then read the case and check its version.
    """
    overridden = runner.api.cases.override(stored_case.id, HIDDEN_METHOD, owner.token)
    deleted = runner.api.cases.delete(stored_case.id, owner.token)

    Verify.response(overridden).is_refused()
    Verify.response(deleted).is_refused()
    after = (
        Verify.response(runner.api.cases.read(stored_case.id)).has_status(200).fits(StoredRecord)
    )
    Verify.value(after.version, Check.RECORD_VERSION).equals(stored_case.version)


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0589")
def test_a_forged_origin_or_host_is_not_honoured(runner: TestRunnerManager) -> None:
    """The server does not reflect a foreign Origin and refuses a foreign Host.

    Flow: read the cases once with a foreign Origin header, once with a foreign Host header.
    """
    with_origin = runner.api.cases.probe({}, {Header.ORIGIN: FOREIGN_ORIGIN})
    with_host = runner.api.cases.probe({}, {Header.HOST: FOREIGN_HOST})

    Verify.response(with_origin).header_excludes(Header.ALLOW_ORIGIN, FOREIGN_ORIGIN)
    Verify.response(with_host).has_status(400)


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0590")
@pytest.mark.parametrize("injection", CASE_INJECTIONS, ids=[case[0] for case in CASE_INJECTIONS])
def test_case_filters_treat_injection_as_data(
    runner: TestRunnerManager, injection: tuple[str, str]
) -> None:
    """Injection through the cases search is answered without a crash or a database leak."""
    response = runner.api.cases.probe({"search": injection[1]})

    Verify.response(response).has_no_server_error().hides_internals()


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0591")
@pytest.mark.parametrize("path", TRAVERSAL_PATHS)
def test_encoded_path_tricks_cannot_read_files(runner: TestRunnerManager, path: str) -> None:
    """An encoded path-traversal request serves nothing outside the API and leaks no internals."""
    response = runner.api.cases.get_path(path)

    Verify.response(response).has_no_server_error().hides_internals()
    Verify.items(response.text()).excludes(TRAVERSAL_SIGN)


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0592")
def test_a_scan_of_test_runner_finds_no_serious_issue(zap_scanner: ZapScanner) -> None:
    """An OWASP ZAP scan of the local Test Runner finds no alert of medium risk or higher."""
    try:
        scan = zap_scanner.scan()
    except ZapUnavailableError:
        pytest.skip(SelectionMessage.NO_ZAP)

    Verify.value(list(scan.serious()), Check.SERIOUS_ALERTS).equals([])
