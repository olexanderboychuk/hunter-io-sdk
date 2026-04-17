## Hunter SDK Documentation

This project is a small, strongly-typed, async Python SDK for the
[Hunter.io v2 API](https://hunter.io/api-documentation/v2).

It demonstrates a clean architecture split into:

- **Client layer**: a fluent, endpoint-oriented interface (`HunterClient`).
- **Service layer**: orchestration + persistence (`EmailVerificationService`).
- **Storage layer**: a sandbox in-memory repository (`InMemoryRepository`).
- **Models/DTOs**: Pydantic v2 frozen models for response validation.

The codebase is designed to be:

- **Strictly typed**: `mypy --strict` must pass.
- **Style compliant**: `wemake-python-styleguide` must pass.
- **Tested**: unit tests rely on `pytest` + `pytest-mock` and mock HTTP calls.

## Quickstart

Install (from the repository root):

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
```

Run the ready-made demos:

- `main.py`: verifies a couple of emails and stores results.
- `run_sdk_demo.py`: calls all three supported endpoints and prints a summary.

Example:

```bash
export HUNTER_API_KEY="YOUR_KEY"
python run_sdk_demo.py
```

## Public API overview

The SDK exposes:

- `HunterClient`: async, fluent entry point.
- `EmailVerificationService`: orchestrates verification and repository writes.
- `Repository` and `InMemoryRepository`: sandbox storage abstraction.
- Exceptions under the `HunterError` hierarchy.

The recommended usage is:

- Use `HunterClient` directly for one-off API calls.
- Use `EmailVerificationService` when you want the SDK to also store results.

## Fluent client

`HunterClient` is an async context manager that owns a shared HTTP transport:

```python
import asyncio

from hunter_sdk import HunterClient


async def run() -> None:
    async with HunterClient(api_key="...") as client:
        verification = await client.emails.verify("patrick@stripe.com")
        count = await client.emails.count("stripe.com")
        search = await client.domains.search("stripe.com")

        print(verification.status, count.total, len(search.emails))


asyncio.run(run())
```

### Endpoints implemented

The client supports 3 Hunter.io v2 endpoints:

- **Email verification**: `GET /v2/email-verifier`
- **Email count**: `GET /v2/email-count`
- **Domain search**: `GET /v2/domain-search`

These are exposed via namespaces:

- `client.emails.verify(email: str) -> EmailVerification`
- `client.emails.count(domain: str) -> EmailCount`
- `client.domains.search(domain: str) -> DomainSearch`

## Service layer

The service layer demonstrates orchestration and persistence as a separate
concern from the client itself.

`EmailVerificationService` composes:

- a `HunterClient` for the network call,
- a `Repository[Email, VerificationRecord]` for storage.

API:

- `verify_and_store(email) -> VerificationRecord` (async)
- `get(email) -> VerificationRecord`
- `list_all() -> list[VerificationRecord]`
- `forget(email) -> None`

Example:

```python
import asyncio

from hunter_sdk import EmailVerificationService, HunterClient, InMemoryRepository
from hunter_sdk.models import VerificationRecord


async def run() -> None:
    repo: InMemoryRepository[str, VerificationRecord] = InMemoryRepository()
    async with HunterClient(api_key="...") as client:
        service = EmailVerificationService(client, repo)
        record = await service.verify_and_store("patrick@stripe.com")
        print(record.verification.status)

    print(len(repo.list_all()))


asyncio.run(run())
```

### Persistence behavior

- The repository key is the email string you verified.
- The stored value is a `VerificationRecord`:
  - `verification`: the `EmailVerification` DTO returned by the API
  - `stored_at`: UTC timestamp of when the record was persisted

If the API request fails (an exception is raised), **nothing is written to the
repository**.

## Storage layer

The storage abstraction is the `Repository` protocol, with a sandbox
in-memory implementation.

### Repository protocol

The protocol is generic and defines CRUD semantics:

- `add(key, entity) -> entity`
- `get(key) -> entity`
- `list_all() -> list[entity]`
- `update(key, entity) -> entity`
- `delete(key) -> None`

### InMemoryRepository

`InMemoryRepository` is backed by a Python `dict`. It raises
`RecordNotFoundError` on missing keys for:

- `get()`
- `update()`
- `delete()`

This repository is intentionally simple and non-persistent: it exists to show
how the SDK could be wired to a real database or cache via the same protocol.

## Models (Pydantic v2 DTOs)

All DTOs are **frozen** and configured to **ignore unknown fields** returned by
the API.

### `EmailVerification`

Represents the `data` payload from the `email-verifier` endpoint.

Key fields:

- `email: str`
- `status: VerificationStatus` (a `Literal` union)
- `score: int`
- boolean flags: `regexp`, `gibberish`, `disposable`, `webmail`, `mx_records`,
  `smtp_server`, `smtp_check`, `accept_all`, `block`

`status` is restricted to:

- `valid`, `invalid`, `accept_all`, `webmail`, `disposable`, `unknown`

### `EmailCount`

Represents the `data` payload from the `email-count` endpoint.

- `total: int`
- `personal_emails: int`
- `generic_emails: int`

### `DomainSearch` and `DomainSearchEntry`

Represents the `data` payload from the `domain-search` endpoint.

- `DomainSearch.domain: str`
- `DomainSearch.emails: tuple[DomainSearchEntry, ...]`

`DomainSearchEntry` fields:

- `email: str` (validated from Hunter's `value` field)
- `first_name: str | None`
- `last_name: str | None`

### `VerificationRecord`

Storage wrapper written by the service layer:

- `verification: EmailVerification`
- `stored_at: datetime` (UTC)

## Error handling

All SDK exceptions inherit from `HunterError`.

### API errors

Network/HTTP failures are raised as:

- `HunterAPIError`: base for non-2xx responses / malformed payloads
- `HunterAuthError`: `401` or `403`
- `HunterNotFoundError`: `404`
- `HunterRateLimitError`: `429`

All API exceptions carry an optional `status_code` attribute.

### Storage errors

Repository failures are raised as:

- `StorageError`: base class
- `RecordNotFoundError`: missing key access

Example:

```python
from hunter_sdk import HunterAPIError, HunterRateLimitError

try:
    ...
except HunterRateLimitError:
    ...
except HunterAPIError as exc:
    print(exc.status_code, str(exc))
```

## Testing notes

All HTTP interactions are mocked.

- The test suite patches `httpx.AsyncClient.get` or `AsyncHttpTransport.get`
  using `pytest-mock` (`mocker.AsyncMock`).
- This ensures unit tests do not hit the network and remain deterministic.

## Development commands

```bash
flake8 src tests main.py run_sdk_demo.py
mypy --strict src main.py run_sdk_demo.py tests
pytest --cov=hunter_sdk --cov-report=term-missing
```

