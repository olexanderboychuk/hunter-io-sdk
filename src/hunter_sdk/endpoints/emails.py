"""Email-related Hunter.io endpoints: verification and count."""

from hunter_sdk._typing import Domain, Email
from hunter_sdk.http import AsyncHttpTransport
from hunter_sdk.models import EmailCount, EmailVerification


class EmailsEndpoint:
    """Namespace that exposes the email-centric Hunter.io endpoints."""

    def __init__(self, transport: AsyncHttpTransport) -> None:
        """Bind the endpoint to a shared :class:`AsyncHttpTransport`."""
        self._transport = transport

    async def verify(self, email: Email) -> EmailVerification:
        """Return the deliverability verdict for ``email``."""
        payload = await self._transport.get('/email-verifier', {'email': email})
        return EmailVerification.model_validate(payload)

    async def count(self, domain: Domain) -> EmailCount:
        """Return the publicly known email count for ``domain``."""
        payload = await self._transport.get('/email-count', {'domain': domain})
        return EmailCount.model_validate(payload)
