"""A database source for tests that must not reach a database."""

from typing import NoReturn

from resources.messages import Failure
from resources.test_data.server import CLOSED_DATABASE


class ClosedDatabase:
    """Fails as a database that does not answer."""

    def connect(self) -> NoReturn:
        """Fail."""
        raise ConnectionError(Failure.NO_DATABASE.format(problem=CLOSED_DATABASE))
