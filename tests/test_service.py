"""Unit tests for :class:`hunter_sdk.service.EmailVerificationRecorder`."""

import pytest
from pytest_mock import MockerFixture

from hunter_sdk import (
    EmailVerificationRecorder,
    HunterAPIError,
    HunterClient,
    InMemoryRepository,
)
from hunter_sdk.http import AsyncHttpTransport
from hunter_sdk.models import VerificationRecord
from tests.conftest import FAKE_VERIFIER_PAYLOAD


async def test_record_persists_record(
    mocker: MockerFixture,
    client: HunterClient,
    repo: InMemoryRepository[str, VerificationRecord],
) -> None:
    http_get = mocker.patch.object(AsyncHttpTransport, 'get', new_callable=mocker.AsyncMock)
    http_get.return_value = FAKE_VERIFIER_PAYLOAD
    recorder = EmailVerificationRecorder(client, repo)

    record = await recorder.record('patrick@stripe.com')

    http_get.assert_awaited_once_with('/email-verifier', {'email': 'patrick@stripe.com'})
    assert record.verification.email == 'patrick@stripe.com'
    assert record.verification.status == 'valid'
    assert repo.get('patrick@stripe.com') is record


async def test_record_propagates_api_error_without_persisting(
    mocker: MockerFixture,
    client: HunterClient,
    repo: InMemoryRepository[str, VerificationRecord],
) -> None:
    http_get = mocker.patch.object(AsyncHttpTransport, 'get', new_callable=mocker.AsyncMock)
    http_get.side_effect = HunterAPIError('boom', status_code=500)
    recorder = EmailVerificationRecorder(client, repo)

    with pytest.raises(HunterAPIError):
        await recorder.record('patrick@stripe.com')

    assert repo.list_all() == []
