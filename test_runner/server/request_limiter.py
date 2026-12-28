"""Limits how many requests one visitor can send."""

import ipaddress
import time
from collections import Counter
from collections.abc import Callable


class RequestLimiter:
    """Counts the requests of each address, and forgets them every minute.

    Each copy of the server counts for itself. The limit of the network in front of
    it covers all copies; this one still holds when that is missing.
    """

    seconds = 60
    most_addresses = 10_000

    def __init__(self, most: int = 120, clock: Callable[[], float] = time.monotonic) -> None:
        self._most = most
        self._clock = clock
        self._started = clock()
        self._counts: Counter[str] = Counter()

    def allows(self, address: str) -> bool:
        """Count one request, and return whether it is within the limit."""
        now = self._clock()
        # Forgetting early when there are too many addresses keeps the memory small.
        if now - self._started >= self.seconds or len(self._counts) >= self.most_addresses:
            self._counts.clear()
            self._started = now
        network = self.network(address)
        self._counts[network] += 1
        return self._counts[network] <= self._most

    @staticmethod
    def network(address: str) -> str:
        """Count a whole IPv6 network as one, because one person can use all of it."""
        try:
            parsed = ipaddress.ip_address(address)
        except ValueError:
            return ""
        if parsed.version == 4:  # noqa: PLR2004
            return address
        return str(ipaddress.ip_network((address, 64), strict=False))
