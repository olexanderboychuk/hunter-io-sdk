"""Fluent facade that wires endpoint namespaces onto a shared transport."""

from types import TracebackType
from typing import Self

from hunter_sdk._typing import DEFAULT_TIMEOUT_SECONDS
from hunter_sdk.endpoints.domains import DomainsEndpoint
from hunter_sdk.endpoints.emails import EmailsEndpoint
from hunter_sdk.http import AsyncHttpTransport


class HunterClient:
    """Top-level Hunter.io v2 SDK client with a fluent namespace API."""

    def __init__(
        self,
        api_key: str,
        *,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
    ) -> None:
        """Create the transport and pre-bind endpoint namespaces."""
        self._transport = AsyncHttpTransport(api_key=api_key, timeout=timeout)
        self.emails = EmailsEndpoint(self._transport)
        self.domains = DomainsEndpoint(self._transport)

    async def __aenter__(self) -> Self:
        """Enter an ``async with`` block, returning ``self`` unchanged."""
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Release the underlying transport when the block exits."""
        await self.aclose()

    async def aclose(self) -> None:
        """Release the underlying HTTP connection pool."""
        await self._transport.aclose()
