"""In-memory repositories for static reference data (skus, warehouses)."""
from typing import Dict, List, Optional

from fulfillment.models.catalog import Sku, Warehouse
from fulfillment.repositories.base import Repository


class SkuRepository(Repository[Sku]):
    def __init__(self) -> None:
        self._skus: Dict[str, Sku] = {}

    def get(self, entity_id: str) -> Optional[Sku]:
        return self._skus.get(entity_id)

    def list_all(self) -> List[Sku]:
        return list(self._skus.values())

    def save(self, entity: Sku) -> Sku:
        self._skus[entity.id] = entity
        return entity

    def delete(self, entity_id: str) -> None:
        self._skus.pop(entity_id, None)


class WarehouseRepository(Repository[Warehouse]):
    def __init__(self) -> None:
        self._warehouses: Dict[str, Warehouse] = {}

    def get(self, entity_id: str) -> Optional[Warehouse]:
        return self._warehouses.get(entity_id)

    def list_all(self) -> List[Warehouse]:
        return list(self._warehouses.values())

    def save(self, entity: Warehouse) -> Warehouse:
        self._warehouses[entity.id] = entity
        return entity

    def delete(self, entity_id: str) -> None:
        self._warehouses.pop(entity_id, None)
