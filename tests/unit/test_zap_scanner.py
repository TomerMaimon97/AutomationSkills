"""The ZAP report parser keeps only serious findings, so a real weakness would fail a scan."""

from utilities.types.json import Json
from utilities.types.zap import ZapScan
from utilities.verifications.verify import Verify

# A traditional-JSON report with one high-risk and one low-risk alert on one site.
REPORT: Json = {
    "site": [
        {
            "alerts": [
                {
                    "pluginid": "40018",
                    "alert": "SQL Injection",
                    "riskcode": "3",
                    "instances": [{"method": "GET", "uri": "http://gateway/api/cases?search=1"}],
                },
                {
                    "pluginid": "10020",
                    "alert": "Missing Anti-clickjacking Header",
                    "riskcode": "1",
                    "instances": [{"method": "GET", "uri": "http://gateway/"}],
                },
            ]
        }
    ]
}
CLEAN_REPORT: Json = {"site": [{"alerts": []}]}


def test_the_parser_flattens_every_alert() -> None:
    """Every alert in the report, of any risk, becomes one flat alert."""
    scan = ZapScan.from_report(REPORT)

    Verify.value(len(scan.alerts)).equals(2)


def test_only_medium_or_higher_alerts_are_serious() -> None:
    """A high-risk finding is serious; a low-risk one is not, so a real weakness fails the scan."""
    scan = ZapScan.from_report(REPORT)

    serious = scan.serious()
    Verify.value(len(serious)).equals(1)
    Verify.value(serious[0].name).equals("SQL Injection")
    Verify.value(serious[0].method).equals("GET")


def test_a_clean_report_has_nothing_serious() -> None:
    """A report with no alerts leaves nothing to explain."""
    scan = ZapScan.from_report(CLEAN_REPORT)

    Verify.value(list(scan.serious())).equals([])
