"""One specification on the page of a product."""

from dataclasses import dataclass, field

from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class SpecificationRow:
    """A row of the specifications. Without a unit, it has no element for one."""

    row: Element
    name: Element = field(init=False)
    value: Element = field(init=False)
    unit: Element = field(init=False)

    def __post_init__(self) -> None:
        self.name = self.row.by_test_id("spec-name")
        self.value = self.row.by_test_id("spec-value-text")
        self.unit = self.row.by_test_id("spec-unit")
