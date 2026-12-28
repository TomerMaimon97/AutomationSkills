"""Answers of the Test Runner API about test runs."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True, kw_only=True)
class StoredRun:
    """A stored run."""

    id: int
    started_at: datetime


@dataclass(frozen=True, slots=True, kw_only=True)
class StoredRuns:
    """The newest runs."""

    items: tuple[StoredRun, ...]
