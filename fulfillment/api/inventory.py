"""Read-only inventory lookups."""
from fastapi import APIRouter

router = APIRouter(prefix="/inventory", tags=["inventory"])


@router.get("/{sku_id}/{warehouse_id}/available")
def get_available(sku_id: str, warehouse_id: str) -> dict:
    from fulfillment.api.app import inventory_service

    available = inventory_service.get_available_quantity(sku_id, warehouse_id)
    return {"sku_id": sku_id, "warehouse_id": warehouse_id, "available": available}
