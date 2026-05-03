"""In-memory cache for available-to-promise (ATP) quantities.

ATP for a (sku, warehouse) pair is on_hand - reserved. Recomputing it means
reading the inventory record, so callers cache the last-known value rather
than hitting the repository on every lookup. Every code path that changes
on_hand or reserved is expected to call `invalidate` for the affected key
immediately after writing through to the repository — see
InventoryService.reserve_stock / release_stock for the convention.
"""
import time
from typing import Dict, Optional, Tuple

CacheKey = Tuple[str, str]  # (sku_id, warehouse_id)


class AvailabilityCache:
    def __init__(self, ttl_seconds: float = 30.0) -> None:
        self._ttl_seconds = ttl_seconds
        self._entries: Dict[CacheKey, Tuple[int, float]] = {}

    def get(self, sku_id: str, warehouse_id: str) -> Optional[int]:
        key = (sku_id, warehouse_id)
        entry = self._entries.get(key)
        if entry is None:
            return None
        value, stored_at = entry
        if time.monotonic() - stored_at > self._ttl_seconds:
            del self._entries[key]
            return None
        return value

    def set(self, sku_id: str, warehouse_id: str, value: int) -> None:
        self._entries[(sku_id, warehouse_id)] = (value, time.monotonic())

    def invalidate(self, sku_id: str, warehouse_id: str) -> None:
        self._entries.pop((sku_id, warehouse_id), None)
