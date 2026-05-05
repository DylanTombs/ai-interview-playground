"""Stock levels for a sku at a specific warehouse."""
from dataclasses import dataclass


@dataclass(frozen=True)
class InventoryRecord:
    sku_id: str
    warehouse_id: str
    quantity_on_hand: int
    quantity_reserved: int

    @property
    def quantity_available(self) -> int:
        return self.quantity_on_hand - self.quantity_reserved
