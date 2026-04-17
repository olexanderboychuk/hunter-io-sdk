"""Pydantic v2 DTOs returned by the SDK and stored by the repository."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from hunter_sdk._typing import VerificationStatus


class FrozenModel(BaseModel):
    """Immutable Pydantic base that ignores unknown fields from the API."""

    model_config = ConfigDict(frozen=True, extra='ignore')


class EmailVerification(FrozenModel):
    """Result payload of the ``/email-verifier`` endpoint."""

    email: str
    status: VerificationStatus
    score: int = 0
    regexp: bool = False
    gibberish: bool = False
    disposable: bool = False
    webmail: bool = False
    mx_records: bool = False
    smtp_server: bool = False
    smtp_check: bool = False
    accept_all: bool = False
    block: bool = False


class EmailCount(FrozenModel):
    """Result payload of the ``/email-count`` endpoint."""

    total: int = 0
    personal_emails: int = 0
    generic_emails: int = 0


class DomainSearchEntry(FrozenModel):
    """Single email entry returned by the ``/domain-search`` endpoint."""

    email: str = Field(validation_alias='value')
    first_name: str | None = None
    last_name: str | None = None


class DomainSearch(FrozenModel):
    """Result payload of the ``/domain-search`` endpoint."""

    domain: str
    emails: tuple[DomainSearchEntry, ...] = ()


class VerificationRecord(FrozenModel):
    """Persistence wrapper that records when a verification was stored."""

    verification: EmailVerification
    stored_at: datetime
