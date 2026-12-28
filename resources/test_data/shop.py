"""A made-up site for testing settings, rules and reports."""

from pathlib import Path

from resources.names import EnvironmentName
from resources.types.change import Change
from src.shared.types.environment import Availability, Environment

SHOP_FILE = Path(__file__).with_name("shop_prod.yaml")
SHOP = Environment(
    site="shop",
    name=EnvironmentName.PROD,
    label="Exists: live public site",
    availability=Availability.EXISTS,
    ui_url="https://shop.example",
    features=frozenset({"products"}),
)
LOCAL_URL = "http://localhost:4200"
SHOP_API_URL = "https://api.shop.example"
SUPPORTED = frozenset({"products"})
UNSUPPORTED = frozenset({"carts", "totp"})
UNSUPPORTED_TEXT = "carts, totp"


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
