"""The address behind the dashboard. It lists the newest runs through the runs page."""

from fastapi import APIRouter

from resources.names import ServerPath
from test_runner.server.access import Cached, Database
from test_runner.server.storage.dashboard import DashboardStore
from test_runner.server.types.dashboard_page import PageSummary

router = APIRouter()


@router.get(ServerPath.DASHBOARD, dependencies=[Cached])
def read_dashboard(database: Database) -> list[PageSummary]:
    """Return the numbers of every page of the tested sites."""
    return DashboardStore(database).pages()
