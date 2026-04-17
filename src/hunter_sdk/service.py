"""Service layer that orchestrates the API client and the repository."""

from datetime import datetime, timezone

from hunter_sdk._typing import Email
from hunter_sdk.client import HunterClient
from hunter_sdk.models import VerificationRecord
from hunter_sdk.storage import Repository


class EmailVerificationService:
    """Verify emails through the SDK client and persist the outcome."""

    def __init__(
        self,
        client: HunterClient,
        repository: Repository[Email, VerificationRecord],
    ) -> None:
        """Inject the collaborators the service depends on."""
        self._client = client
        self._repository = repository

    async def verify_and_store(self, email: Email) -> VerificationRecord:
        """Verify ``email`` through Hunter and store the wrapped record."""
        verification = await self._client.emails.verify(email)
        record = VerificationRecord(
            verification=verification,
            stored_at=datetime.now(timezone.utc),
        )
        return self._repository.add(email, record)

    def get(self, email: Email) -> VerificationRecord:
        """Return a previously stored verification record for ``email``."""
        return self._repository.get(email)

    def list_all(self) -> list[VerificationRecord]:
        """Return every stored verification record."""
        return self._repository.list_all()

    def forget(self, email: Email) -> None:
        """Delete the stored verification record for ``email``."""
        self._repository.delete(email)
