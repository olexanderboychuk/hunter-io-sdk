"""Standalone script demonstrating usage of the Hunter SDK."""

import asyncio
import logging
import os
import sys
from typing import Final

from hunter_sdk import EmailVerificationService, HunterClient, InMemoryRepository
from hunter_sdk.models import DomainSearch, EmailCount, VerificationRecord

_LOGGER: Final = logging.getLogger('hunter_sdk.run_demo')
_EMAIL: Final[str] = 'patrick@stripe.com'
_DOMAIN: Final[str] = 'stripe.com'


async def _fetch_all(
    client: HunterClient,
    service: EmailVerificationService,
) -> tuple[VerificationRecord, EmailCount, DomainSearch]:
    verification_record, count, search = await asyncio.gather(
        service.verify_and_store(_EMAIL),
        client.emails.count(_DOMAIN),
        client.domains.search(_DOMAIN),
    )
    return verification_record, count, search


async def _run(api_key: str) -> None:
    repository: InMemoryRepository[str, VerificationRecord] = InMemoryRepository()

    async with HunterClient(api_key=api_key) as client:
        service = EmailVerificationService(client, repository)
        fetched = await _fetch_all(client, service)

    _log_results(fetched, len(repository.list_all()))


def _log_results(
    fetched: tuple[VerificationRecord, EmailCount, DomainSearch],
    stored_count: int,
) -> None:
    verification_record, count, search = fetched
    _LOGGER.info('verify: %s -> %s', _EMAIL, verification_record.verification.status)
    _LOGGER.info('count:  %s -> total=%d', _DOMAIN, count.total)
    _LOGGER.info('search: %s -> %d emails', _DOMAIN, len(search.emails))
    _LOGGER.info('stored_records=%d', stored_count)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format='%(message)s')

    api_key = os.environ.get('HUNTER_API_KEY')
    if not api_key:
        sys.exit('HUNTER_API_KEY environment variable is required')

    asyncio.run(_run(api_key))


if __name__ == '__main__':
    main()
