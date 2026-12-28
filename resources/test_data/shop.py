"""A made-up site for testing settings, rules and reports."""

from dataclasses import dataclass
from pathlib import Path

from resources.names import EnvironmentName
from src.shared.settings import Availability, Environment

SHOP_FILE = Path(__file__).with_name("shop_prod.yaml")
SHOP = Environment(
    site="shop",
    name=EnvironmentName.PROD,
    label="Exists: live public site",
    availability=Availability.EXISTS,
    ui_url="https://shop.example",
    features=frozenset({"products"}),
)
SHOP_API_URL = "https://api.shop.example"
SUPPORTED = frozenset({"products"})
UNSUPPORTED = frozenset({"carts", "totp"})
UNSUPPORTED_TEXT = "carts, totp"


@dataclass(frozen=True, slots=True, kw_only=True)
class Change:
    """A change to one setting that must be rejected."""

    field: str
    value: str | int | None


INVALID_CHANGES = (
    Change(field="max_workers", value=0),
    Change(field="max_wrokers", value=2),
    Change(field="ui_url", value=None),
    Change(field="ui_url", value="not-a-url"),
)
UNKNOWN_ENVIRONMENTS = (
    ("shop", "missing"),
    ("../shop", "prod"),
    ("shop", "../../secret"),
    ("SHOP", "prod"),
)
