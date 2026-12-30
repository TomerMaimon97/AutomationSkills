"""Data from an OWASP ZAP scan, parsed from its traditional-JSON report."""

from dataclasses import dataclass

from pydantic import TypeAdapter

from utilities.types.json import Json

# ZAP risk codes: 0 informational, 1 low, 2 medium, 3 high.
MEDIUM_RISK = 2


@dataclass(frozen=True, slots=True, kw_only=True)
class ZapAlert:
    """One finding of a scan, flattened from a report's nested shape."""

    rule: str
    name: str
    risk: int
    method: str
    url: str


@dataclass(frozen=True, slots=True, kw_only=True)
class _Instance:
    method: str = ""
    uri: str = ""


@dataclass(frozen=True, slots=True, kw_only=True)
class _RawAlert:
    pluginid: str = ""
    alert: str = ""
    riskcode: str = "0"
    instances: tuple[_Instance, ...] = ()


@dataclass(frozen=True, slots=True, kw_only=True)
class _Site:
    alerts: tuple[_RawAlert, ...] = ()


@dataclass(frozen=True, slots=True, kw_only=True)
class _Report:
    site: tuple[_Site, ...] = ()


@dataclass(frozen=True, slots=True, kw_only=True)
class ZapScan:
    """The findings of one scan."""

    alerts: tuple[ZapAlert, ...]

    def serious(self) -> tuple[ZapAlert, ...]:
        """The alerts of medium risk or higher, which a scan must not leave unexplained."""
        return tuple(alert for alert in self.alerts if alert.risk >= MEDIUM_RISK)

    @classmethod
    def from_report(cls, report: Json) -> "ZapScan":
        """Build a scan from a ZAP traditional-JSON report."""
        parsed = TypeAdapter(_Report).validate_python(report)
        alerts = tuple(
            ZapAlert(
                rule=raw.pluginid,
                name=raw.alert,
                risk=int(raw.riskcode),
                method=raw.instances[0].method if raw.instances else "",
                url=raw.instances[0].uri if raw.instances else "",
            )
            for site in parsed.site
            for raw in site.alerts
        )
        return cls(alerts=alerts)
