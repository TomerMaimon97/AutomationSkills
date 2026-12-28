"""Locust integration: runs a load scenario in a process of its own."""

import subprocess
import sys
import tempfile
from dataclasses import asdict
from pathlib import Path

from pydantic import TypeAdapter

from resources.messages import Attachment, Failure, PolicyMessage, Step
from src.shared.policy import RunPolicy
from src.shared.types.environment import Environment
from src.shared.types.load import LoadPlan
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.types.load import LoadEntry, LoadResult

ROOT = Path(__file__).resolve().parents[3]


class LoadRunner:
    """Runs load scenarios against an environment that allows it."""

    grace_seconds = 40

    def __init__(self, environment: Environment, plan: LoadPlan | None) -> None:
        self._environment = environment
        self._plan = plan
        self._report = AllureReport()

    def run(self, scenario: Path) -> LoadResult:
        """Run a scenario and return what it measured.

        Raises:
            PermissionError: If the environment does not allow load tests.
            RuntimeError: If Locust ends without a result.
        """
        plan = self._plan
        if plan is None or not self._environment.allows_load:
            target = RunPolicy(self._environment).target
            raise PermissionError(PolicyMessage.NO_LOAD.format(target=target))
        with (
            self._report.step(Step.LOAD.format(users=plan.users, seconds=plan.seconds)),
            tempfile.TemporaryDirectory() as folder,
        ):
            output = Path(folder) / "result"
            process = subprocess.run(  # noqa: S603
                [
                    *(sys.executable, "-m", "locust", "--headless", "--only-summary"),
                    *("--locustfile", str(scenario)),
                    *("--host", self._host()),
                    *("--users", str(plan.users), "--spawn-rate", str(plan.spawn_rate)),
                    *("--run-time", f"{plan.seconds}s"),
                    *("--json-file", str(output)),
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                timeout=plan.seconds + self.grace_seconds,
                check=False,
            )
            # Locust exits with an error when a request failed, but still writes its result.
            written = output.with_suffix(".json")
            if not written.is_file():
                raise RuntimeError(Failure.LOAD.format(output=process.stderr[-2000:]))
            entries = TypeAdapter(list[LoadEntry]).validate_json(written.read_bytes())
            result = LoadResult.from_entries(entries)
            self._report.attach_json(Attachment.LOAD, asdict(result))
        return result

    def _host(self) -> str:
        """Return the API's address, without the slow lookup of ``localhost``.

        Windows tries IPv6 first, which adds two seconds to every new connection.
        """
        return str(self._environment.api_url).replace("//localhost", "//127.0.0.1")
