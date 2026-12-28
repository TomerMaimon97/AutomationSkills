"""Answers of an API that checks its input."""

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True, kw_only=True)
class FieldErrors:
    """What is wrong with each field. An accepted request has no errors."""

    errors: dict[str, list[str]] = field(default_factory=dict)
