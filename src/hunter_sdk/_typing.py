"""Shared type aliases and constants for the Hunter SDK."""

from typing import Final, Literal, TypeAlias

HUNTER_BASE_URL: Final[str] = 'https://api.hunter.io/v2'
DEFAULT_TIMEOUT_SECONDS: Final[float] = 10.0

Email: TypeAlias = str
Domain: TypeAlias = str

VerificationStatus: TypeAlias = Literal[
    'valid',
    'invalid',
    'accept_all',
    'webmail',
    'disposable',
    'unknown',
]
