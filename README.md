# Hunter SDK

An async Python SDK for the [Hunter.io v2 API](https://hunter.io/api-documentation/v2)
with an in-memory sandbox storage and a small service layer that ties the two
together.

The SDK is deliberately small and opinionated so that it is easy to read,
fully type-checked under `mypy --strict`, and linter-clean under
[`wemake-python-styleguide`](https://github.com/wemake-services/wemake-python-styleguide).

## Features

- Fluent async client: `async with HunterClient(...) as h: await h.emails.verify(...)`
- Covered endpoints: `email-verifier`, `email-count`, `domain-search`
- Pydantic v2 DTOs with frozen models
- Repository pattern storage (generic `Protocol`, in-memory implementation)
- `EmailVerificationService` that orchestrates client + repository
- Custom exception hierarchy mapped from HTTP status codes

## Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
```

## Usage

```python
import asyncio

from hunter_sdk import (
    EmailVerificationService,
    HunterClient,
    InMemoryRepository,
)
from hunter_sdk.models import VerificationRecord


async def main() -> None:
    repo: InMemoryRepository[str, VerificationRecord] = InMemoryRepository()
    async with HunterClient(api_key="...") as client:
        service = EmailVerificationService(client, repo)
        record = await service.verify_and_store("patrick@stripe.com")
        print(record.verification.status)


asyncio.run(main())
```

See `main.py` for a runnable example that reads `HUNTER_API_KEY` from the
environment.

## Documentation

See `DOCUMENTATION.md` for:

- SDK public surface and fluent API
- Service + repository behavior
- DTO/model descriptions
- Error handling semantics

## Layout

```text
src/hunter_sdk/
    client.py         # HunterClient fluent facade
    endpoints/        # Per-resource endpoint classes
    http.py           # httpx-backed async transport
    models.py         # Pydantic v2 DTOs
    service.py        # EmailVerificationService (client + repo)
    storage.py        # Repository protocol + InMemoryRepository
    exceptions.py     # HunterError hierarchy + StorageError
    _typing.py        # Final constants, Literal, TypeAlias
```

## Development

```bash
flake8 src tests
mypy --strict src
pytest --cov=hunter_sdk --cov-report=term-missing
```
