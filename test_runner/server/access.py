"""What routes ask for: a database connection, and proof of who is asking."""

import secrets
from collections.abc import Iterator
from typing import Annotated, Final

from fastapi import Depends, HTTPException, Request, Response, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from resources.messages import ServerMessage
from test_runner.server.storage.change_counter import ChangeCounter
from test_runner.server.types.record import Author
from test_runner.server.types.services import Services
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase

Credentials = Annotated[HTTPAuthorizationCredentials | None, Depends(HTTPBearer(auto_error=False))]
# The network in front of the server keeps public answers this long, which absorbs floods.
PUBLIC_ANSWER: Final = "public, max-age=0, s-maxage=30"


def services(request: Request) -> Services:
    """Return the server's services."""
    found: Services = request.app.state.services
    return found


SharedServices = Annotated[Services, Depends(services)]


def _is(expected: str, credentials: HTTPAuthorizationCredentials | None) -> bool:
    """Return whether this token was sent. A token that is not set never matches."""
    if not expected or credentials is None:
        return False
    # Takes equally long for every wrong token, so the time gives nothing away.
    return secrets.compare_digest(credentials.credentials.encode(), expected.encode())


def require_owner(shared: SharedServices, credentials: Credentials) -> None:
    """Refuse everyone except the owner. Online there is none."""
    if not _is(shared.owner_token, credentials):
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, ServerMessage.OWNER_ONLY, {"WWW-Authenticate": "Bearer"}
        )


def require_uploader(shared: SharedServices, credentials: Credentials) -> None:
    """Refuse everyone except the owner and programs with the upload token."""
    if not _is(shared.upload_token, credentials):
        require_owner(shared, credentials)


def database(shared: SharedServices) -> Iterator[PostgresDatabase]:
    """Open a connection for one request, and save its changes when it succeeds."""
    with shared.connect() as connection:
        yield connection


def allow_caching(response: Response, credentials: Credentials) -> None:
    """Let the network keep the answers that everyone gets."""
    if credentials is None:
        response.headers["Cache-Control"] = PUBLIC_ANSWER


# "function" saves the changes before the answer is sent, so a failure is reported.
Database = Annotated[PostgresDatabase, Depends(database, scope="function")]


def author(shared: SharedServices, credentials: Credentials) -> Author:
    """Return who is changing a record. Everyone may, but a wrong token is refused."""
    if credentials is None:
        return Author.VISITOR
    require_owner(shared, credentials)
    return Author.OWNER


ChangeAuthor = Annotated[Author, Depends(author)]


def count_change(
    who: ChangeAuthor, shared: SharedServices, connection: Database, request: Request
) -> None:
    """Refuse a visitor who made too many changes today."""
    if who is Author.VISITOR:
        counter = ChangeCounter(connection, shared.visitor_key, shared.most_changes)
        counter.count(request.state.visitor)


Counted = Depends(count_change)
UploaderOnly = Depends(require_uploader)
Cached = Depends(allow_caching)
