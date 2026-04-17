"""Thin async HTTP transport over :mod:`httpx` for Hunter.io v2."""

from http import HTTPStatus
from types import MappingProxyType
from typing import Any, Mapping

import httpx

from hunter_sdk._typing import DEFAULT_TIMEOUT_SECONDS, HUNTER_BASE_URL
from hunter_sdk.exceptions import (
    HunterAPIError,
    HunterAuthError,
    HunterNotFoundError,
    HunterRateLimitError,
)

_STATUS_TO_EXCEPTION: Mapping[int, type[HunterAPIError]] = MappingProxyType({
    HTTPStatus.UNAUTHORIZED.value: HunterAuthError,
    HTTPStatus.FORBIDDEN.value: HunterAuthError,
    HTTPStatus.NOT_FOUND.value: HunterNotFoundError,
    HTTPStatus.TOO_MANY_REQUESTS.value: HunterRateLimitError,
})


def _raise_for_status(response: httpx.Response) -> None:
    """Translate HTTP error codes into rich SDK exceptions."""
    status = response.status_code
    if status < HTTPStatus.BAD_REQUEST.value:
        return
    exc_cls = _STATUS_TO_EXCEPTION.get(status, HunterAPIError)
    message = response.text or response.reason_phrase or 'Hunter API error'
    raise exc_cls(message, status_code=status)


def _unwrap_payload(body: object) -> Mapping[str, Any]:
    """Return the ``data`` block of a Hunter.io response envelope."""
    if not isinstance(body, Mapping):
        raise HunterAPIError('Malformed response: expected JSON object')
    payload = body.get('data')
    if not isinstance(payload, Mapping):
        raise HunterAPIError("Malformed response: missing 'data' field")
    return payload


class AsyncHttpTransport:
    """Minimal async transport that authenticates and unwraps Hunter responses."""

    def __init__(
        self,
        api_key: str,
        *,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
        base_url: str = HUNTER_BASE_URL,
    ) -> None:
        """Create an underlying :class:`httpx.AsyncClient` for ``base_url``."""
        self._api_key = api_key
        self._client = httpx.AsyncClient(base_url=base_url, timeout=timeout)

    async def aclose(self) -> None:
        """Close the underlying HTTP client and its connection pool."""
        await self._client.aclose()

    async def get(self, path: str, query: Mapping[str, str]) -> Mapping[str, Any]:
        """Execute a GET request and return the Hunter ``data`` payload."""
        merged = dict(query)
        merged['api_key'] = self._api_key
        response = await self._client.get(path, params=merged)
        _raise_for_status(response)
        return _unwrap_payload(response.json())
