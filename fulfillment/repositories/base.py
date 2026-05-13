"""Abstract repository interface.

Concrete repositories in this package are in-memory dicts, but business
logic should only ever depend on this interface so a real database-backed
implementation can be swapped in later without touching the service layer.
"""
from abc import ABC, abstractmethod
from typing import Generic, List, Optional, TypeVar

T = TypeVar("T")


class Repository(ABC, Generic[T]):
    @abstractmethod
    def get(self, entity_id: str) -> Optional[T]:
        ...

    @abstractmethod
    def list_all(self) -> List[T]:
        ...

    @abstractmethod
    def save(self, entity: T) -> T:
        ...

    @abstractmethod
    def delete(self, entity_id: str) -> None:
        ...
