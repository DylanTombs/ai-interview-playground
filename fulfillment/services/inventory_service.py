"""Stock queries and mutations for a single sku/warehouse pair."""
from dataclasses import replace

from fulfillment.core.cache import AvailabilityCache
from fulfillment.core.exceptions import InsufficientStockError, SkuNotFoundError
from fulfillment.models.inventory import InventoryRecord
from fulfillment.repositories.inventory_repo import InventoryRepository


class InventoryService:
    def __init__(self, inventory_repo: InventoryRepository, cache: AvailabilityCache) -> None:
        self._inventory_repo = inventory_repo
        self._cache = cache

    def get_available_quantity(self, sku_id: str, warehouse_id: str) -> int:
        cached = self._cache.get(sku_id, warehouse_id)
        if cached is not None:
            return cached

        record = self._inventory_repo.get_by_sku_and_warehouse(sku_id, warehouse_id)
        available = record.quantity_available if record else 0
        self._cache.set(sku_id, warehouse_id, available)
        return available

    def reserve_stock(self, sku_id: str, warehouse_id: str, quantity: int) -> InventoryRecord:
        record = self._inventory_repo.get_by_sku_and_warehouse(sku_id, warehouse_id)
        available = record.quantity_available if record else 0
        if record is None or available < quantity:
            raise InsufficientStockError(sku_id, quantity, available)

        updated = replace(record, quantity_reserved=record.quantity_reserved + quantity)
        saved = self._inventory_repo.save(updated)
        self._cache.invalidate(sku_id, warehouse_id)
        return saved

    def release_stock(self, sku_id: str, warehouse_id: str, quantity: int) -> InventoryRecord:
        record = self._inventory_repo.get_by_sku_and_warehouse(sku_id, warehouse_id)
        if record is None:
            raise SkuNotFoundError(sku_id)

        updated = replace(record, quantity_reserved=max(0, record.quantity_reserved - quantity))
        saved = self._inventory_repo.save(updated)
        self._cache.invalidate(sku_id, warehouse_id)
        return saved

    def release_expired_reservation_stock(
        self, sku_id: str, warehouse_id: str, quantity: int
    ) -> InventoryRecord:
        """Frees stock held by a reservation that expired before the order
        was allocated. Added alongside the reservation-expiry sweep in
        AllocationService rather than reusing release_stock, since at the
        time expired holds needed to skip the "was this ever reserved"
        checks release_stock did. Functionally the same repo write today.
        """
        record = self._inventory_repo.get_by_sku_and_warehouse(sku_id, warehouse_id)
        if record is None:
            raise SkuNotFoundError(sku_id)

        updated = replace(record, quantity_reserved=max(0, record.quantity_reserved - quantity))
        return self._inventory_repo.save(updated)
