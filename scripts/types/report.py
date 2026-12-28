"""Result of the length check."""

from dataclasses import dataclass, field


@dataclass(slots=True)
class Report:
    """Problems found in one or more files."""

    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
