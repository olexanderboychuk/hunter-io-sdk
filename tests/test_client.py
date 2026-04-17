"""Unit tests for :class:`hunter_sdk.client.HunterClient` and its transport."""

import httpx
import pytest
from pytest_mock import MockerFixture

from hunter_sdk import (
    HunterAPIError,
    HunterAuthError,
    HunterClient,
    HunterNotFoundError,
    HunterRateLimitError,
)
from hunter_sdk.http import AsyncHttpTransport
from tests.conftest import FAKE_VERIFIER_PAYLOAD


async def test_exposes_fluent_endpoint_namespaces(client: HunterClient) -> None:
    assert client.emails is not None
    assert client.domains is not None


async def test_async_context_manager_closes_transport(mocker: MockerFixture) -> None:
    aclose = mocker.patch.object(AsyncHttpTransport, 'aclose', new_callable=mocker.AsyncMock)
    hunter = HunterClient(api_key='k')
    async with hunter as bound:
        assert bound is hunter
    aclose.assert_awaited_once()


async def test_get_returns_unwrapped_data(mocker: MockerFixture) -> None:
    response = httpx.Response(200, json={'data': dict(FAKE_VERIFIER_PAYLOAD), 'meta': {}})
    http_get = mocker.patch.object(httpx.AsyncClient, 'get', new_callable=mocker.AsyncMock)
    http_get.return_value = response

    async with HunterClient(api_key='k') as hunter:
        verification = await hunter.emails.verify('patrick@stripe.com')

    assert verification.email == 'patrick@stripe.com'
    assert verification.status == 'valid'
    http_get.assert_awaited_once()


async def test_get_raises_on_missing_data_envelope(mocker: MockerFixture) -> None:
    response = httpx.Response(200, json={'meta': {}})
    mocker.patch.object(httpx.AsyncClient, 'get', new_callable=mocker.AsyncMock, return_value=response)

    async with HunterClient(api_key='k') as hunter:
        with pytest.raises(HunterAPIError):
            await hunter.emails.verify('patrick@stripe.com')


async def test_get_raises_when_body_is_not_a_mapping(mocker: MockerFixture) -> None:
    response = httpx.Response(200, json=['not', 'an', 'object'])
    mocker.patch.object(httpx.AsyncClient, 'get', new_callable=mocker.AsyncMock, return_value=response)

    async with HunterClient(api_key='k') as hunter:
        with pytest.raises(HunterAPIError):
            await hunter.emails.verify('patrick@stripe.com')


@pytest.mark.parametrize(
    ('status_code', 'expected_exc'),
    [
        (401, HunterAuthError),
        (403, HunterAuthError),
        (404, HunterNotFoundError),
        (429, HunterRateLimitError),
        (500, HunterAPIError),
    ],
)
async def test_status_codes_map_to_exceptions(
    mocker: MockerFixture,
    status_code: int,
    expected_exc: type[HunterAPIError],
) -> None:
    response = httpx.Response(status_code, text='boom')
    mocker.patch.object(httpx.AsyncClient, 'get', new_callable=mocker.AsyncMock, return_value=response)

    async with HunterClient(api_key='k') as hunter:
        with pytest.raises(expected_exc) as exc_info:
            await hunter.emails.verify('patrick@stripe.com')

    assert exc_info.value.status_code == status_code


async def test_domain_search_returns_entries(mocker: MockerFixture) -> None:
    payload = {
        'domain': 'stripe.com',
        'emails': [
            {'value': 'patrick@stripe.com', 'first_name': 'Patrick', 'last_name': 'C'},
        ],
    }
    response = httpx.Response(200, json={'data': payload, 'meta': {}})
    mocker.patch.object(httpx.AsyncClient, 'get', new_callable=mocker.AsyncMock, return_value=response)

    async with HunterClient(api_key='k') as hunter:
        search = await hunter.domains.search('stripe.com')

    assert search.domain == 'stripe.com'
    assert len(search.emails) == 1
    assert search.emails[0].email == 'patrick@stripe.com'


async def test_email_count_parses_totals(mocker: MockerFixture) -> None:
    payload = {'total': 42, 'personal_emails': 30, 'generic_emails': 12}
    response = httpx.Response(200, json={'data': payload, 'meta': {}})
    mocker.patch.object(httpx.AsyncClient, 'get', new_callable=mocker.AsyncMock, return_value=response)

    async with HunterClient(api_key='k') as hunter:
        count = await hunter.emails.count('stripe.com')

    assert count.total == 42
    assert count.personal_emails == 30
    assert count.generic_emails == 12
