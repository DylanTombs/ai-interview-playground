"""In-memory repository for per-warehouse stock records."""
from typing import Dict, List, Optional, Tuple

from fulfillment.models.inventory import InventoryRecord
from fulfillment.repositories.base import Repository

_Key = Tuple[str, str]  # (sku_id, warehouse_id)


class InventoryRepository(Repository[InventoryRecord]):
    """Keyed by (sku_id, warehouse_id) rather than a single id, since stock
    is tracked per warehouse. `get`/`delete` take the composite key as a
    "sku_id:warehouse_id" string to satisfy the shared Repository interface;
    prefer `get_by_sku_and_warehouse` for normal use.
    """

    def __init__(self) -> None:
        self._records: Dict[_Key, InventoryRecord] = {}

    def get_by_sku_and_warehouse(self, sku_id: str, warehouse_id: str) -> Optional[InventoryRecord]:
        return self._records.get((sku_id, warehouse_id))

    def list_by_sku(self, sku_id: str) -> List[InventoryRecord]:
        return [r for r in self._records.values() if r.sku_id == sku_id]

    def get(self, entity_id: str) -> Optional[InventoryRecord]:
        sku_id, _, warehouse_id = entity_id.partition(":")
        return self.get_by_sku_and_warehouse(sku_id, warehouse_id)

    def list_all(self) -> List[InventoryRecord]:
        return list(self._records.values())

    def save(self, entity: InventoryRecord) -> InventoryRecord:
        self._records[(entity.sku_id, entity.warehouse_id)] = entity
        return entity

    def delete(self, entity_id: str) -> None:
        sku_id, _, warehouse_id = entity_id.partition(":")
        self._records.pop((sku_id, warehouse_id), None)
