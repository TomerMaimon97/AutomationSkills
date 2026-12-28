"""The addresses that every page uses."""

from typing import Annotated, Final

from fastapi import APIRouter, Depends

from resources.names import ServerPath
from test_runner.server.access import Database, SharedServices, is_owner
from test_runner.server.storage.question_counter import QuestionCounter
from test_runner.server.types.record import NumberRow
from test_runner.server.types.services import Health, SignIn, Visitor

ALIVE: Final = "SELECT 1 AS number"

router = APIRouter()


@router.get(ServerPath.HEALTH)
def read_health(database: Database) -> Health:
    """Ask the database for something small. A daily call keeps it from being paused.

    It also removes the assistant's counts of earlier days.
    """
    QuestionCounter(database, "").forget()
    return Health(healthy=bool(database.rows(NumberRow, ALIVE)))


@router.get(ServerPath.SIGN_IN)
def read_sign_in(shared: SharedServices) -> SignIn:
    """Return how the browser signs someone in."""
    return shared.sign_in


@router.get(ServerPath.ME)
def read_visitor(owner: Annotated[bool, Depends(is_owner)]) -> Visitor:
    """Return what the signed-in user may do."""
    return Visitor(can_edit=owner)
