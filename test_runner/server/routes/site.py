"""The addresses that every page uses."""

from typing import Final

from fastapi import APIRouter

from resources.names import ServerPath
from test_runner.server.access import Database, SharedServices
from test_runner.server.storage.question_counter import QuestionCounter
from test_runner.server.types.record import NumberRow
from test_runner.server.types.services import Health, SiteSettings

ALIVE: Final = "SELECT 1 AS number"

router = APIRouter()


@router.get(ServerPath.HEALTH)
def read_health(database: Database) -> Health:
    """Ask the database for something small. A daily call keeps it from being paused.

    It also removes the assistant's counts of earlier days.
    """
    QuestionCounter(database, "").forget()
    return Health(healthy=bool(database.rows(NumberRow, ALIVE)))


@router.get(ServerPath.SETTINGS)
def read_settings(shared: SharedServices) -> SiteSettings:
    """Return what this copy of the website offers."""
    return SiteSettings(has_assistant=shared.writer is not None)
