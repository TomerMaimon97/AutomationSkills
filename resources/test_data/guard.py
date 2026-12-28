"""Made-up site and requests for the tests of the guard against changes."""

from src.shared.types.environment import Availability, Environment

SITE = Environment(
    site="toolshop",
    name="prod",
    label="Made up",
    availability=Availability.EXISTS,
    ui_url="https://shop.example.com",
    api_url="https://api.shop.example.com",
)
_API = SITE.api_url
ANALYTICS_URL = "https://analytics.example.org/collect"

ALLOWED_REQUESTS = (
    ("PUT", f"{_API}/carts/01abc/product/quantity"),
    ("DELETE", f"{_API}/carts/01abc/product/01DEF"),
    ("DELETE", f"{_API}/carts/01abc"),
    ("POST", f"{_API}/payment/check"),
    ("POST", f"{_API}/Payment/CHECK"),
    ("POST", f"{SITE.ui_url}/cdn-cgi/rum"),
)
# Each one goes to the shop itself, so it also fails the test.
STOPPED_REQUESTS = (
    ("POST", f"{_API}/invoices"),
    ("POST", f"{_API}/invoices/guest"),
    ("POST", f"{_API}/INVOICES/Guest"),
    ("POST", f"{_API}/v2/orders"),
    ("POST", f"{_API}/invoices/cdn-cgi/rum"),
    ("POST", f"{SITE.ui_url}/api/invoices"),
    ("POST", f"{SITE.ui_url}/payment/check"),
    ("POST", "https://orders.shop.example.com/payment/check"),
    ("POST", f"{_API}/carts/01abc"),
    ("PUT", f"{_API}/carts/01abc/product/quantity/more"),
    ("DELETE", f"{_API}/carts/01abc%2F..%2Finvoices"),
    ("PATCH", f"{_API}/payment/check"),
)
THIRD_PARTY_REQUESTS = (
    ("POST", ANALYTICS_URL),
    # An address that only looks like the shop's own.
    ("POST", f"{ANALYTICS_URL}?to={_API}/payment/check"),
    ("POST", "https://api.shop.example.com.example.org/payment/check"),
)
