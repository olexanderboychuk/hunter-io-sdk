"""Repository pattern primitives backed by an in-memory dictionary."""

from typing import Generic, Protocol, TypeVar

from hunter_sdk.exceptions import RecordNotFoundError

KeyT = TypeVar('KeyT')
ValueT = TypeVar('ValueT')
_KeyContra = TypeVar('_KeyContra', contravariant=True)
_ValueInv = TypeVar('_ValueInv')


class Repository(Protocol[_KeyContra, _ValueInv]):
    """CRUD protocol any concrete storage implementation must satisfy."""

    def add(self, key: _KeyContra, entity: _ValueInv) -> _ValueInv:
        """Store ``entity`` under ``key`` and return the stored value."""

    def get(self, key: _KeyContra) -> _ValueInv:
        """Return the entity stored under ``key``."""

    def list_all(self) -> list[_ValueInv]:
        """Return every stored entity."""

    def update(self, key: _KeyContra, entity: _ValueInv) -> _ValueInv:
        """Replace the entity stored under ``key`` with ``entity``."""

    def delete(self, key: _KeyContra) -> None:
        """Remove the entity stored under ``key``."""


class InMemoryRepository(Generic[KeyT, ValueT]):
    """Sandbox :class:`Repository` implementation backed by a :class:`dict`."""

    def __init__(self) -> None:
        """Initialise an empty backing store."""
        self._store: dict[KeyT, ValueT] = {}

    def add(self, key: KeyT, entity: ValueT) -> ValueT:
        """Insert or overwrite ``entity`` under ``key``."""
        self._store[key] = entity
        return entity

    def get(self, key: KeyT) -> ValueT:
        """Return the entity stored under ``key`` or raise."""
        try:
            return self._store[key]
        except KeyError as err:
            raise RecordNotFoundError(key) from err

    def list_all(self) -> list[ValueT]:
        """Return a list snapshot of all stored entities."""
        return list(self._store.values())

    def update(self, key: KeyT, entity: ValueT) -> ValueT:
        """Replace the entity stored under ``key`` or raise if missing."""
        if key not in self._store:
            raise RecordNotFoundError(key)
        self._store[key] = entity
        return entity

    def delete(self, key: KeyT) -> None:
        """Remove the entity under ``key`` or raise if missing."""
        try:
            self._store.pop(key)
        except KeyError as err:
            raise RecordNotFoundError(key) from err
