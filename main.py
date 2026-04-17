"""Runnable example that verifies a few emails and stores the results."""

import asyncio
import logging
import os
import sys
from typing import Final

from hunter_sdk import EmailVerificationService, HunterClient, InMemoryRepository
from hunter_sdk.models import VerificationRecord

_LOGGER: Final = logging.getLogger('hunter_sdk.demo')

_EMAILS_TO_CHECK: Final[tuple[str, ...]] = (
    'patrick@stripe.com',
    'nobody@example.com',
)


async def _verify_all(service: EmailVerificationService) -> None:
    """Verify every email in the demo fixture concurrently through ``service``."""
    records = await asyncio.gather(
        *(service.verify_and_store(email) for email in _EMAILS_TO_CHECK),
    )
    for email, record in zip(_EMAILS_TO_CHECK, records, strict=True):
        _LOGGER.info('Verified %s -> %s', email, record.verification.status)


async def _run(api_key: str) -> None:
    """Wire the collaborators and run the demo verification flow."""
    repository: InMemoryRepository[str, VerificationRecord] = InMemoryRepository()
    async with HunterClient(api_key=api_key) as client:
        service = EmailVerificationService(client, repository)
        await _verify_all(service)
    _LOGGER.info('Stored %d records total', len(repository.list_all()))


def main() -> None:
    """Entry point used when running ``python main.py`` directly."""
    logging.basicConfig(level=logging.INFO, format='%(message)s')
    api_key = os.environ.get('HUNTER_API_KEY')
    if not api_key:
        sys.exit('HUNTER_API_KEY environment variable is required')
    asyncio.run(_run(api_key))


if __name__ == '__main__':
    main()
