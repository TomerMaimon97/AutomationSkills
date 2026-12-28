"""What routes ask for: a database connection, and proof of who is asking."""

import secrets
from collections.abc import Iterator
from typing import Annotated, Final

from fastapi import Depends, HTTPException, Request, Response, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from resources.messages import ServerMessage
from test_runner.server.types.services import Services
from utilities.integrations.jwt_utils.jwt_verifier import InvalidTokenError
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase

Credentials = Annotated[HTTPAuthorizationCredentials | None, Depends(HTTPBearer(auto_error=False))]
# The network in front of the server keeps public answers this long, which absorbs floods.
PUBLIC_ANSWER: Final = "public, max-age=0, s-maxage=30"


def services(request: Request) -> Services:
    """Return the server's services."""
    found: Services = request.app.state.services
    return found


SharedServices = Annotated[Services, Depends(services)]


def signed_in_user(shared: SharedServices, credentials: Credentials) -> str:
    """Return the ID of the signed-in user, or refuse the request."""
    if shared.verifier is not None and credentials is not None:
        try:
            return shared.verifier.user_id(credentials.credentials)
        except InvalidTokenError:
            pass
    raise HTTPException(
        status.HTTP_401_UNAUTHORIZED, ServerMessage.SIGN_IN, {"WWW-Authenticate": "Bearer"}
    )


SignedInUser = Annotated[str, Depends(signed_in_user)]


def is_owner(shared: SharedServices, user_id: SignedInUser) -> bool:
    """Return whether the signed-in user owns the site."""
    return bool(shared.owner_id) and user_id == shared.owner_id


def require_owner(owner: Annotated[bool, Depends(is_owner)]) -> None:
    """Refuse everyone except the owner."""
    if not owner:
        raise HTTPException(status.HTTP_403_FORBIDDEN, ServerMessage.OWNER_ONLY)


def require_uploader(shared: SharedServices, credentials: Credentials) -> None:
    """Refuse everyone except the owner and programs with the upload token."""
    if shared.upload_token and credentials is not None:
        sent, expected = credentials.credentials.encode(), shared.upload_token.encode()
        # Takes equally long for every wrong token, so the time gives nothing away.
        if secrets.compare_digest(sent, expected):
            return
    require_owner(is_owner(shared, signed_in_user(shared, credentials)))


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
OwnerOnly = Depends(require_owner)
UploaderOnly = Depends(require_uploader)
Cached = Depends(allow_caching)
