"""Unit tests for :class:`hunter_sdk.service.EmailVerificationService`."""

import pytest
from pytest_mock import MockerFixture

from hunter_sdk import (
    EmailVerificationService,
    HunterAPIError,
    HunterClient,
    InMemoryRepository,
    RecordNotFoundError,
)
from hunter_sdk.http import AsyncHttpTransport
from hunter_sdk.models import VerificationRecord
from tests.conftest import FAKE_VERIFIER_PAYLOAD


async def test_verify_and_store_persists_record(
    mocker: MockerFixture,
    client: HunterClient,
    repo: InMemoryRepository[str, VerificationRecord],
) -> None:
    http_get = mocker.patch.object(AsyncHttpTransport, 'get', new_callable=mocker.AsyncMock)
    http_get.return_value = FAKE_VERIFIER_PAYLOAD
    service = EmailVerificationService(client, repo)

    record = await service.verify_and_store('patrick@stripe.com')

    http_get.assert_awaited_once_with('/email-verifier', {'email': 'patrick@stripe.com'})
    assert record.verification.email == 'patrick@stripe.com'
    assert record.verification.status == 'valid'
    assert repo.get('patrick@stripe.com') is record


async def test_verify_and_store_propagates_api_error_without_persisting(
    mocker: MockerFixture,
    client: HunterClient,
    repo: InMemoryRepository[str, VerificationRecord],
) -> None:
    http_get = mocker.patch.object(AsyncHttpTransport, 'get', new_callable=mocker.AsyncMock)
    http_get.side_effect = HunterAPIError('boom', status_code=500)
    service = EmailVerificationService(client, repo)

    with pytest.raises(HunterAPIError):
        await service.verify_and_store('patrick@stripe.com')

    assert repo.list_all() == []


def test_get_returns_previously_stored_record(
    client: HunterClient,
    repo: InMemoryRepository[str, VerificationRecord],
    stored_record: VerificationRecord,
) -> None:
    repo.add('patrick@stripe.com', stored_record)
    service = EmailVerificationService(client, repo)

    assert service.get('patrick@stripe.com') is stored_record


def test_list_all_round_trips_stored_records(
    client: HunterClient,
    repo: InMemoryRepository[str, VerificationRecord],
    stored_record: VerificationRecord,
) -> None:
    repo.add('patrick@stripe.com', stored_record)
    service = EmailVerificationService(client, repo)

    assert service.list_all() == [stored_record]


def test_forget_removes_stored_record(
    client: HunterClient,
    repo: InMemoryRepository[str, VerificationRecord],
    stored_record: VerificationRecord,
) -> None:
    repo.add('patrick@stripe.com', stored_record)
    service = EmailVerificationService(client, repo)

    service.forget('patrick@stripe.com')

    with pytest.raises(RecordNotFoundError):
        service.get('patrick@stripe.com')
