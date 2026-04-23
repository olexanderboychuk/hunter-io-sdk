"""Service layer that orchestrates the API client and the repository."""

from datetime import datetime, timezone

from hunter_sdk._typing import Email
from hunter_sdk.client import HunterClient
from hunter_sdk.models import EmailVerification, VerificationRecord
from hunter_sdk.storage import Repository


class EmailVerificationRecorder:
    """Record email verification outcomes into a repository."""

    def __init__(
        self,
        client: HunterClient,
        repository: Repository[Email, VerificationRecord],
    ) -> None:
        """Inject the collaborators the service depends on."""
        self._client = client
        self._repository = repository

    async def record(self, email: Email) -> VerificationRecord:
        """Verify ``email`` through Hunter and persist the resulting record."""
        verification = await self._verify(email)
        record = self._to_record(verification)
        return self._store(email, record)

    async def _verify(self, email: Email) -> EmailVerification:
        return await self._client.emails.verify(email)

    def _store(self, email: Email, record: VerificationRecord) -> VerificationRecord:
        return self._repository.add(email, record)

    def _to_record(self, verification: EmailVerification) -> VerificationRecord:
        return VerificationRecord(
            verification=verification,
            stored_at=datetime.now(timezone.utc),
        )
