"""OWASP ZAP integration: scans a private copy through a read-only gateway in Docker."""

import json
import os
import subprocess
import tempfile
from dataclasses import asdict
from pathlib import Path
from urllib.parse import urlsplit

import yaml

from resources.messages import Attachment, Failure, PolicyMessage, Step
from src.shared.policy import RunPolicy
from src.shared.types.environment import Availability, Environment
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.types.zap import ZapScan

ROOT = Path(__file__).resolve().parents[3]
ZAP_DIR = ROOT / "test_runner" / "docker" / "zap"
# The gateway reaches the host's local ports under this name from inside Docker.
DOCKER_HOST = "host.docker.internal"
REPORT_NAME = "report.json"


class ZapUnavailableError(RuntimeError):
    """Raised when Docker or the pinned ZAP image is not on this computer, so a scan is skipped."""


class ZapScanner:
    """Runs a capped ZAP scan against a private copy and returns its alerts."""

    grace_seconds = 300

    def __init__(self, environment: Environment) -> None:
        self._environment = environment
        self._report = AllureReport()

    def scan(self) -> ZapScan:
        """Scan the environment under test.

        Raises:
            PermissionError: If the environment is not a private copy.
            ZapUnavailableError: If Docker or the ZAP image is missing, so the test should skip.
            RuntimeError: If ZAP writes no report.
        """
        if self._environment.availability is not Availability.PRIVATE:
            raise PermissionError(
                PolicyMessage.NO_SCAN.format(target=RunPolicy(self._environment).target)
            )
        if not self._docker_has_zap():
            raise ZapUnavailableError(str(ZAP_DIR))
        target = RunPolicy(self._environment).target
        with (
            self._report.step(Step.ZAP_SCAN.format(target=target)),
            tempfile.TemporaryDirectory() as wrk,
        ):
            folder = Path(wrk)
            (folder / "plan.yaml").write_text(yaml.safe_dump(self._plan(), sort_keys=False))
            self._compose(["up", "--abort-on-container-exit", "--exit-code-from", "zap"], folder)
            report = folder / REPORT_NAME
            if not report.is_file():
                self._compose(["down", "-v"], folder)
                raise RuntimeError(Failure.SCAN.format(output=str(folder)))
            scan = ZapScan.from_report(json.loads(report.read_text()))
            self._compose(["down", "-v"], folder)
        self._report.attach_json(Attachment.ZAP, [asdict(alert) for alert in scan.alerts])
        return scan

    def _upstream(self) -> str:
        """The host and port of the local site, as Docker reaches it."""
        parts = urlsplit(str(self._environment.api_url))
        return f"{DOCKER_HOST}:{parts.port}"

    def _plan(self) -> dict[str, object]:
        """A ZAP automation plan: spider, passive wait, a one-minute active scan, a JSON report."""
        context = {
            "name": "target",
            "urls": ["http://gateway/"],
            "includePaths": ["http://gateway/.*"],
        }
        return {
            "env": {"contexts": [context], "parameters": {"failOnError": False}},
            "jobs": [
                {"type": "spider", "parameters": {"context": "target", "maxDuration": 1}},
                {"type": "passiveScan-wait", "parameters": {"maxDuration": 2}},
                {
                    "type": "activeScan",
                    "parameters": {
                        "context": "target",
                        "maxScanDurationInMins": 1,
                        "threadPerHost": 2,
                    },
                },
                {
                    "type": "report",
                    "parameters": {
                        "template": "traditional-json",
                        "reportDir": "/zap/wrk",
                        "reportFile": REPORT_NAME,
                    },
                },
            ],
        }

    def _compose(self, action: list[str], wrk: Path) -> subprocess.CompletedProcess[str]:
        """Run docker compose in the gateway's folder, with the target and work folder set."""
        return subprocess.run(  # noqa: S603
            ["docker", "compose", "-f", str(ZAP_DIR / "compose.yaml"), *action],  # noqa: S607
            cwd=ZAP_DIR,
            env={**os.environ, "TARGET": self._upstream(), "WRK": str(wrk)},
            capture_output=True,
            text=True,
            timeout=self.grace_seconds,
            check=False,
        )

    @staticmethod
    def _docker_has_zap() -> bool:
        """Whether Docker runs here and the pinned ZAP image is present."""
        try:
            done = subprocess.run(  # noqa: S603
                ["docker", "image", "inspect", _image()],  # noqa: S607
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return False
        return done.returncode == 0


def _image() -> str:
    """The pinned ZAP image, read from the compose file so it stays in one place."""
    compose = yaml.safe_load((ZAP_DIR / "compose.yaml").read_text())
    return str(compose["services"]["zap"]["image"])
