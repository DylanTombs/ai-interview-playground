"""Seeds a large number of reservations and times a single allocation.

Run from the repo root with the venv active:

    python scenarios/03-allocation-latency/seed_and_bench.py

Prints p50/p95 over several allocations so you can compare before/after
your fix. Does not touch the running API process -- it builds its own
in-memory service graph the same way fulfillment/api/app.py does.
"""
import statistics
import time
from datetime import datetime, timedelta
from uuid import uuid4

from fulfillment.core.cache import AvailabilityCache
from fulfillment.models.catalog import Sku, Warehouse
from fulfillment.models.fulfillment import Reservation, ReservationStatus
from fulfillment.models.inventory import InventoryRecord
from fulfillment.models.order import Order, OrderLine, OrderStatus
from fulfillment.repositories.inventory_repo import InventoryRepository
from fulfillment.repositories.orders_repo import (
    OrderRepository,
    ReservationRepository,
    ShipmentRepository,
)
from fulfillment.repositories.reference_repo import SkuRepository, WarehouseRepository
from fulfillment.services.allocation_service import AllocationService
from fulfillment.services.inventory_service import InventoryService

NUM_WAREHOUSES = 5
NUM_RESERVATIONS = 300000
NUM_SAMPLES = 20


def build_graph():
    sku_repo = SkuRepository()
    warehouse_repo = WarehouseRepository()
    inventory_repo = InventoryRepository()
    order_repo = OrderRepository()
    reservation_repo = ReservationRepository()
    shipment_repo = ShipmentRepository()

    sku = Sku(id="sku-widget", name="Widget", unit_price_cents=1299)
    sku_repo.save(sku)

    warehouses = [
        Warehouse(id=f"wh-{i}", name=f"Warehouse {i}", region="us")
        for i in range(NUM_WAREHOUSES)
    ]
    for warehouse in warehouses:
        warehouse_repo.save(warehouse)
        inventory_repo.save(
            InventoryRecord(
                sku_id=sku.id,
                warehouse_id=warehouse.id,
                quantity_on_hand=1_000_000,
                quantity_reserved=0,
            )
        )

    # Spread a large number of *other* active reservations across
    # warehouses/skus so _committed_quantity has real work to do, without
    # exhausting stock at the target warehouse.
    for i in range(NUM_RESERVATIONS):
        warehouse = warehouses[i % NUM_WAREHOUSES]
        reservation_repo.save(
            Reservation(
                id=str(uuid4()),
                order_id=f"seed-order-{i}",
                sku_id=sku.id,
                warehouse_id=warehouse.id,
                quantity=1,
                status=ReservationStatus.ACTIVE,
                created_at=datetime.utcnow(),
                expires_at=datetime.utcnow() + timedelta(hours=1),
            )
        )

    inventory_service = InventoryService(inventory_repo, AvailabilityCache())
    allocation_service = AllocationService(
        inventory_service, inventory_repo, warehouse_repo, reservation_repo, shipment_repo
    )
    return allocation_service, sku, order_repo


def main():
    allocation_service, sku, order_repo = build_graph()

    samples_ms = []
    for i in range(NUM_SAMPLES):
        order = Order(
            id=str(uuid4()),
            customer_id="bench-customer",
            lines=(OrderLine(sku_id=sku.id, quantity=1),),
            status=OrderStatus.PENDING,
            created_at=datetime.utcnow(),
        )
        order_repo.save(order)

        start = time.perf_counter()
        allocation_service.allocate_order(order)
        elapsed_ms = (time.perf_counter() - start) * 1000
        samples_ms.append(elapsed_ms)

    samples_ms.sort()
    p50 = statistics.median(samples_ms)
    p95 = samples_ms[int(len(samples_ms) * 0.95) - 1]
    print(f"{NUM_RESERVATIONS} reservations across {NUM_WAREHOUSES} warehouses, {NUM_SAMPLES} samples")
    print(f"p50: {p50:.2f}ms  p95: {p95:.2f}ms  max: {max(samples_ms):.2f}ms")


if __name__ == "__main__":
    main()
