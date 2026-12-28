"""What an accessibility scan finds."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True, order=True)
class Violation:
    """One element that breaks one accessibility rule."""

    rule: str
    element: str


@dataclass(frozen=True, slots=True, kw_only=True)
class ScannedElement:
    """An element as axe reports it. The target is a path of CSS selectors."""

    target: list[str | list[str]]

    @property
    def selector(self) -> str:
        """The path as one piece of text."""
        return " ".join(part if isinstance(part, str) else " ".join(part) for part in self.target)


@dataclass(frozen=True, slots=True, kw_only=True)
class BrokenRule:
    """A rule that axe found broken, with the elements that break it."""

    id: str
    impact: str | None
    nodes: list[ScannedElement]
