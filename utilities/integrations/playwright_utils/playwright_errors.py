"""Playwright integration: errors, without what was typed in the browser."""

from collections.abc import Iterator
from contextlib import contextmanager
from typing import ClassVar, NoReturn

from playwright.sync_api import Error, Locator, TimeoutError  # noqa: A004 - Playwright's own

from resources.messages import Failure
from resources.names import HIDDEN_VALUE

# Let code outside this folder name Playwright's errors without importing Playwright.
BrowserError = Error
BrowserTimeoutError = TimeoutError


class PrivateErrors:
    """Keeps what was typed in the browser out of the errors.

    Example:
        with PrivateErrors.hidden():
            expect(locator).to_be_visible()
    """

    _snapshot = "Aria snapshot:"
    # Every secret entered so far, in case Playwright shows one in another place.
    _entered: ClassVar[set[str]] = set()

    @classmethod
    def fill(cls, field: Locator, secret: str) -> None:
        """Fill a field with a secret, which Playwright quotes after the first line of its error."""
        # Hiding an empty text would put the hidden value between all characters.
        if secret:
            cls._entered.add(secret)
        try:
            field.fill(secret)
        except Error as error:
            reason = error.message.partition("\n")[0]
        else:
            return
        # Raised outside ``except``, or the original error would be printed too.
        cls._fail(reason)

    @staticmethod
    def _fail(reason: str) -> NoReturn:
        """Raise apart from the secret: pytest prints the arguments of the failing function."""
        raise RuntimeError(Failure.HIDDEN_INPUT.format(reason=reason))

    @classmethod
    @contextmanager
    def hidden(cls) -> Iterator[None]:
        """Run a check. Playwright ends its error with the page, including filled passwords.

        A new error is raised here, because pytest prints the arguments of the function where an
        error starts, and there the text of the check could be a secret.
        """
        try:
            yield
        except AssertionError as error:
            message = str(error).partition(cls._snapshot)[0].rstrip()
            for secret in cls._entered:
                message = message.replace(secret, HIDDEN_VALUE)
        else:
            return
        # Without ``from None``, the original error would be printed too.
        raise AssertionError(message) from None
