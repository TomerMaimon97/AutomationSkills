"""The log of the tests and of the Test Runner server."""

import logging
import re
import sys
from io import TextIOWrapper
from typing import Final

from resources.names import LOG_FORMAT, LOG_NAME, LOG_TIME_FORMAT
from utilities.security.secret_hider import SecretHider

LINE_BREAKS: Final = re.compile(r"[\x00-\x1f\x7f-\x9f\u2028\u2029]+")


class Logger:
    """Writes one line per event, without secrets.

    Reports include the log and are public, so never give it request bodies, headers
    or tracebacks. pytest collects the lines itself; a server calls ``start`` first.
    """

    longest = 2_000
    # Only our own log has this level, so other libraries stay out of it.
    _log = logging.getLogger(LOG_NAME)
    _log.setLevel(logging.INFO)

    @classmethod
    def start(cls) -> None:
        """Show the log in the output of this program."""
        if cls._log.handlers:
            return
        if isinstance(sys.stdout, TextIOWrapper):
            # A Windows terminal cannot show every character that a visitor can send.
            sys.stdout.reconfigure(errors="backslashreplace")
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter(LOG_FORMAT, LOG_TIME_FORMAT))
        cls._log.addHandler(handler)
        # The host may show the log of the whole program too, which would repeat each line.
        cls._log.propagate = False

    @classmethod
    def info(cls, text: str) -> None:
        """Record something normal."""
        cls._log.info("%s", cls._clean(text))

    @classmethod
    def warning(cls, text: str) -> None:
        """Record a problem that the program can handle."""
        cls._log.warning("%s", cls._clean(text))

    @classmethod
    def error(cls, text: str) -> None:
        """Record a failure."""
        cls._log.error("%s", cls._clean(text))

    @classmethod
    def _clean(cls, text: str) -> str:
        """Hide secrets, and keep the text on one line so that nobody can forge another."""
        return LINE_BREAKS.sub(" ", SecretHider.hide_in_text(text))[: cls.longest]
