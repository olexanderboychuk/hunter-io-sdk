"""Public surface of the Hunter SDK."""

from hunter_sdk.client import HunterClient as HunterClient
from hunter_sdk.exceptions import HunterAPIError as HunterAPIError
from hunter_sdk.exceptions import HunterAuthError as HunterAuthError
from hunter_sdk.exceptions import HunterError as HunterError
from hunter_sdk.exceptions import HunterNotFoundError as HunterNotFoundError
from hunter_sdk.exceptions import HunterRateLimitError as HunterRateLimitError
from hunter_sdk.exceptions import RecordNotFoundError as RecordNotFoundError
from hunter_sdk.exceptions import StorageError as StorageError
from hunter_sdk.service import EmailVerificationRecorder as EmailVerificationRecorder
from hunter_sdk.storage import InMemoryRepository as InMemoryRepository
from hunter_sdk.storage import Repository as Repository

__all__ = (
    'EmailVerificationRecorder',
    'HunterAPIError',
    'HunterAuthError',
    'HunterClient',
    'HunterError',
    'HunterNotFoundError',
    'HunterRateLimitError',
    'InMemoryRepository',
    'RecordNotFoundError',
    'Repository',
    'StorageError',
)
