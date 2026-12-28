"""Locust integration: the simulated visitor that load scenarios build on.

Import this only in scenarios. Locust changes Python's networking when it is
imported, which breaks Playwright in the same process.
"""

from collections.abc import Mapping
from typing import Any
from urllib.parse import urlsplit

from locust import HttpUser, between, task

from resources.messages import PolicyMessage
from resources.names import LOCAL_HOSTS


class LoadUser(HttpUser):
    """A visitor who repeats one visit, with a short pause in between.

    It refuses any address outside this computer, even when Locust is started by hand.
    """

    abstract = True
    wait_time = between(0.5, 1.5)

    def __init__(self, *args: Any, **kwargs: Any) -> None:  # noqa: ANN401
        super().__init__(*args, **kwargs)  # type: ignore[no-untyped-call]
        if urlsplit(self.host or "").hostname not in LOCAL_HOSTS:
            # Locust logs an ordinary exception and carries on, but not this one.
            raise SystemExit(PolicyMessage.LOAD_IS_LOCAL.format(url=self.host))

    @task
    def repeat_visit(self) -> None:
        """Let Locust repeat the visit."""
        self.visit()

    def visit(self) -> None:
        """Do what one visitor does. Each scenario defines this."""
        raise NotImplementedError

    def get(self, path: str, params: Mapping[str, str | int] | None = None) -> None:
        """Send a request. Locust counts an error status as a failure."""
        self.client.get(path, params=params, name=path)
