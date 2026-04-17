"""Exception hierarchy used throughout the Hunter SDK.

All exceptions inherit from :class:`HunterError` so consumers can catch a single
base for any SDK-level failure, while more specific subclasses let them target
concrete conditions (auth, rate limiting, storage misses, ...).
"""


class HunterError(Exception):
    """Base class for every exception raised by the SDK."""


class HunterAPIError(HunterError):
    """Raised when the Hunter API returns a non-success response."""

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        """Store the originating ``status_code`` alongside the message."""
        self.status_code = status_code
        super().__init__(message)


class HunterAuthError(HunterAPIError):
    """Raised on ``401`` or ``403`` responses."""


class HunterRateLimitError(HunterAPIError):
    """Raised on ``429`` responses."""


class HunterNotFoundError(HunterAPIError):
    """Raised on ``404`` responses."""


class StorageError(HunterError):
    """Base class for errors raised by repository implementations."""


class RecordNotFoundError(StorageError):
    """Raised when a lookup against the repository fails."""

    def __init__(self, key: object) -> None:
        """Build a message that quotes the missing ``key`` for diagnostics."""
        super().__init__('Record not found: {0!r}'.format(key))
