"""Where an outsourced skill comes from."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class Source:
    """Skills to copy from one repository at one commit."""

    url: str
    commit: str
    paths: tuple[str, ...]
