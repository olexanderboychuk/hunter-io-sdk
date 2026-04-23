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
    is_regexp: bool = Field(default=False, validation_alias='regexp', serialization_alias='regexp')
    is_gibberish: bool = Field(default=False, validation_alias='gibberish', serialization_alias='gibberish')
    is_disposable: bool = Field(default=False, validation_alias='disposable', serialization_alias='disposable')
    is_webmail: bool = Field(default=False, validation_alias='webmail', serialization_alias='webmail')
    is_mx_records: bool = Field(default=False, validation_alias='mx_records', serialization_alias='mx_records')
    is_smtp_server: bool = Field(default=False, validation_alias='smtp_server', serialization_alias='smtp_server')
    is_smtp_check: bool = Field(default=False, validation_alias='smtp_check', serialization_alias='smtp_check')
    is_accept_all: bool = Field(default=False, validation_alias='accept_all', serialization_alias='accept_all')
    is_block: bool = Field(default=False, validation_alias='block', serialization_alias='block')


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
