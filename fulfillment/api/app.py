"""FastAPI app wiring: builds the in-memory repositories/services as
process-lifetime singletons and seeds a small amount of sample data so the
API is usable immediately after `uvicorn fulfillment.api.app:app`.
"""
from datetime import datetime

from fastapi import FastAPI

from fulfillment.core.cache import AvailabilityCache
from fulfillment.models.catalog import Sku, Warehouse
from fulfillment.models.inventory import InventoryRecord
from fulfillment.repositories.inventory_repo import InventoryRepository
from fulfillment.repositories.orders_repo import (
    OrderRepository,
    ReservationRepository,
    ShipmentRepository,
)
from fulfillment.repositories.reference_repo import SkuRepository, WarehouseRepository
from fulfillment.services.allocation_service import AllocationService
from fulfillment.services.inventory_service import InventoryService
from fulfillment.services.order_service import OrderService

sku_repo = SkuRepository()
warehouse_repo = WarehouseRepository()
inventory_repo = InventoryRepository()
order_repo = OrderRepository()
reservation_repo = ReservationRepository()
shipment_repo = ShipmentRepository()

availability_cache = AvailabilityCache()
inventory_service = InventoryService(inventory_repo, availability_cache)
order_service = OrderService(order_repo, reservation_repo, inventory_service)
allocation_service = AllocationService(
    inventory_service, inventory_repo, warehouse_repo, reservation_repo, shipment_repo
)


def _seed() -> None:
    skus = [
        Sku(id="sku-widget", name="Widget", unit_price_cents=1299),
        Sku(id="sku-gadget", name="Gadget", unit_price_cents=2499),
    ]
    warehouses = [
        Warehouse(id="wh-east", name="East Regional", region="us-east"),
        Warehouse(id="wh-west", name="West Regional", region="us-west"),
    ]
    for sku in skus:
        sku_repo.save(sku)
    for warehouse in warehouses:
        warehouse_repo.save(warehouse)

    for sku in skus:
        for warehouse in warehouses:
            inventory_repo.save(
                InventoryRecord(
                    sku_id=sku.id,
                    warehouse_id=warehouse.id,
                    quantity_on_hand=50,
                    quantity_reserved=0,
                )
            )


_seed()

app = FastAPI(title="Fulfillment Service", version="0.1.0")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "time": datetime.utcnow().isoformat()}


from fulfillment.api import inventory, orders  # noqa: E402  (routers need the singletons above)

app.include_router(orders.router)
app.include_router(inventory.router)
