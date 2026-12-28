"""Made-up load results, and a visitor that is sent to a public address."""

from resources.test_data.shop import SHOP_API_URL
from src.shared.types.load import LoadLimits, LoadPlan
from utilities.types.load import LoadEntry, LoadResult

LIMITS = LoadLimits(users=5, seconds=20, max_users=50, max_seconds=300)
USUAL_LOAD = LoadPlan(users=5, spawn_rate=5, seconds=20)

ENTRIES = [
    LoadEntry(num_requests=18, num_failures=0, response_times={10: 12, 20: 6}),
    LoadEntry(num_requests=2, num_failures=1, response_times={300: 2}),
]
TOTAL = LoadResult(requests=20, failures=1, median=10, percentile_95=300)
PUBLIC_VISIT = f"""
from locust.env import Environment
from utilities.integrations.locust_utils.locust_user import LoadUser

class Visitor(LoadUser):
    host = "{SHOP_API_URL}"

Visitor(Environment(user_classes=[Visitor]))
"""
