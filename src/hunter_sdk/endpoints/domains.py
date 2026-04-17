"""Domain-related Hunter.io endpoints."""

from hunter_sdk._typing import Domain
from hunter_sdk.http import AsyncHttpTransport
from hunter_sdk.models import DomainSearch


class DomainsEndpoint:
    """Namespace that exposes the domain-centric Hunter.io endpoints."""

    def __init__(self, transport: AsyncHttpTransport) -> None:
        """Bind the endpoint to a shared :class:`AsyncHttpTransport`."""
        self._transport = transport

    async def search(self, domain: Domain) -> DomainSearch:
        """Return the list of emails Hunter knows for ``domain``."""
        payload = await self._transport.get('/domain-search', {'domain': domain})
        return DomainSearch.model_validate(payload)
