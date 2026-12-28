"""Playwright integration: errors, without what was typed in the browser."""

from collections.abc import Callable
from typing import ClassVar, NoReturn

from playwright.sync_api import Error, TimeoutError  # noqa: A004 - Playwright's own

from resources.messages import Failure
from resources.names import HIDDEN_VALUE

# Let code outside this folder name Playwright's errors without importing Playwright.
BrowserError = Error
BrowserTimeoutError = TimeoutError


class PrivateErrors:
    """Does something in the browser, and keeps what was typed there out of the error.

    The shorter error is raised outside ``except``, or the original would be printed too.
    """

    _snapshot = "Aria snapshot:"
    # Every secret entered so far, in case Playwright shows one in another place.
    _entered: ClassVar[set[str]] = set()

    @classmethod
    def enter(cls, action: Callable[[str], None], secret: str) -> None:
        """Enter a secret text. Playwright quotes it in its call log, after the first line."""
        # Hiding an empty text would put the hidden value between all characters.
        if secret:
            cls._entered.add(secret)
        try:
            action(secret)
        except Error as error:
            reason = error.message.partition("\n")[0]
        else:
            return
        cls._fail(reason)

    @staticmethod
    def _fail(reason: str) -> NoReturn:
        """Raise apart from the secret: pytest prints the arguments of the failing function."""
        raise RuntimeError(Failure.HIDDEN_INPUT.format(reason=reason))

    @classmethod
    def verify(cls, check: Callable[[], None]) -> None:
        """Run a check. Playwright ends its error with the page, including filled passwords."""
        try:
            check()
        except AssertionError as error:
            message = str(error).partition(cls._snapshot)[0].rstrip()
            for secret in cls._entered:
                message = message.replace(secret, HIDDEN_VALUE)
        else:
            return
        raise AssertionError(message)
