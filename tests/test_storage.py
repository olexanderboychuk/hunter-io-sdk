"""Unit tests for :class:`hunter_sdk.storage.InMemoryRepository`."""

import pytest

from hunter_sdk import InMemoryRepository, RecordNotFoundError


def test_add_returns_stored_entity() -> None:
    repo: InMemoryRepository[str, int] = InMemoryRepository()
    stored = repo.add('k', 1)
    assert stored == 1
    assert repo.get('k') == 1


def test_get_missing_key_raises() -> None:
    repo: InMemoryRepository[str, int] = InMemoryRepository()
    with pytest.raises(RecordNotFoundError):
        repo.get('absent')


def test_list_all_returns_every_value() -> None:
    repo: InMemoryRepository[str, int] = InMemoryRepository()
    repo.add('a', 1)
    repo.add('b', 2)
    assert sorted(repo.list_all()) == [1, 2]


def test_update_replaces_existing_entity() -> None:
    repo: InMemoryRepository[str, int] = InMemoryRepository()
    repo.add('k', 1)
    assert repo.update('k', 5) == 5
    assert repo.get('k') == 5


def test_update_missing_key_raises() -> None:
    repo: InMemoryRepository[str, int] = InMemoryRepository()
    with pytest.raises(RecordNotFoundError):
        repo.update('absent', 1)


def test_delete_removes_entry() -> None:
    repo: InMemoryRepository[str, int] = InMemoryRepository()
    repo.add('k', 1)
    repo.delete('k')
    with pytest.raises(RecordNotFoundError):
        repo.get('k')


def test_delete_missing_key_raises() -> None:
    repo: InMemoryRepository[str, int] = InMemoryRepository()
    with pytest.raises(RecordNotFoundError):
        repo.delete('absent')
