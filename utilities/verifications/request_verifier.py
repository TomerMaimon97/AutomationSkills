"""Verifies requests that the browser sent."""

from collections.abc import Mapping
from typing import Self
from urllib.parse import parse_qsl, urlsplit

from pydantic import TypeAdapter

from resources.messages import Check
from utilities.types.json import Json
from utilities.types.request import Request
from utilities.verifications.value_verifier import ValueVerifier


class RequestVerifier:
    """Verifies one request that the browser sent. Failures never show its headers.

    Example:
        Verify.request(request.value).carries_token(token)
    """

    def __init__(self, request: Request) -> None:
        self._request = request

    def carries_token(self, token: str) -> Self:
        """Verify that the request is signed in with this token."""
        # Compared here: pytest prints the arguments of the function that fails.
        is_sent = self._request.headers.get("authorization") == f"Bearer {token}"
        ValueVerifier(is_sent, Check.SESSION_SENT).equals(expected=True)
        return self

    def asks_for(self, query: dict[str, str]) -> Self:
        """Verify the whole query of the address. Failures show it."""
        sent = dict(parse_qsl(urlsplit(self._request.url).query, keep_blank_values=True))
        ValueVerifier(sent, Check.QUERY).equals(query)
        return self

    def sends_fields(self, prefix: str) -> dict[str, Json]:
        """Verify that the body has fields whose names start with this, and return only them."""
        body = TypeAdapter(dict[str, Json]).validate_json(self._request.post_data or "{}")
        fields = {name: value for name, value in body.items() if name.startswith(prefix)}
        ValueVerifier(fields, Check.SENT_FIELDS).differs_from({})
        return fields

    def sends(self, fields: Mapping[str, Json]) -> Self:
        """Verify that the request sent JSON with these values. It may hold more."""
        sent = TypeAdapter(dict[str, Json]).validate_json(self._request.post_data or "{}")
        ValueVerifier({name: sent.get(name) for name in fields}, Check.SENT).equals(dict(fields))
        return self
