"""Shared pytest fixtures and fake payload builders for the test suite."""

from collections.abc import AsyncIterator, Mapping
from datetime import datetime, timezone
from types import MappingProxyType

import pytest

from hunter_sdk import HunterClient, InMemoryRepository
from hunter_sdk.models import EmailVerification, VerificationRecord

FAKE_VERIFIER_PAYLOAD: Mapping[str, object] = MappingProxyType({
    'email': 'patrick@stripe.com',
    'status': 'valid',
    'score': 95,
    'regexp': True,
    'gibberish': False,
    'disposable': False,
    'webmail': False,
    'mx_records': True,
    'smtp_server': True,
    'smtp_check': True,
    'accept_all': False,
    'block': False,
})


@pytest.fixture
def repo() -> InMemoryRepository[str, VerificationRecord]:
    """Return a fresh in-memory repository for verification records."""
    return InMemoryRepository()


@pytest.fixture
async def client() -> AsyncIterator[HunterClient]:
    """Yield a :class:`HunterClient` bound to a throwaway API key."""
    hunter = HunterClient(api_key='fake-api-key')
    try:
        yield hunter
    finally:
        await hunter.aclose()


@pytest.fixture
def stored_record() -> VerificationRecord:
    """Build a ``VerificationRecord`` without touching the network."""
    verification = EmailVerification.model_validate(FAKE_VERIFIER_PAYLOAD)
    return VerificationRecord(
        verification=verification,
        stored_at=datetime(2024, 1, 1, tzinfo=timezone.utc),
    )
