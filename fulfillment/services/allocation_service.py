"""Turns a pending order into reserved stock and a shipment."""
import logging
from dataclasses import replace
from datetime import datetime, timedelta
from typing import List, Optional
from uuid import uuid4

from fulfillment.models.fulfillment import (
    Reservation,
    ReservationStatus,
    Shipment,
    ShipmentStatus,
)
from fulfillment.models.order import Order, OrderStatus
from fulfillment.models.catalog import Warehouse
from fulfillment.repositories.inventory_repo import InventoryRepository
from fulfillment.repositories.orders_repo import ReservationRepository, ShipmentRepository
from fulfillment.repositories.reference_repo import WarehouseRepository
from fulfillment.services.inventory_service import InventoryService

logger = logging.getLogger(__name__)

RESERVATION_TTL_MINUTES = 30


class AllocationService:
    def __init__(
        self,
        inventory_service: InventoryService,
        inventory_repo: InventoryRepository,
        warehouse_repo: WarehouseRepository,
        reservation_repo: ReservationRepository,
        shipment_repo: ShipmentRepository,
    ) -> None:
        self._inventory_service = inventory_service
        self._inventory_repo = inventory_repo
        self._warehouse_repo = warehouse_repo
        self._reservation_repo = reservation_repo
        self._shipment_repo = shipment_repo

    def allocate_order(self, order: Order) -> Order:
        """Allocate warehouse stock for every line in an order.

        Expires stale reservations, picks a warehouse per line, reserves
        stock, opens a shipment record, and logs the outcome — grew line by
        line as fulfillment requirements were added, nobody's split it since.
        """
        self._expire_stale_reservations()

        reservations_created: List[Reservation] = []
        for line in order.lines:
            warehouse = self._find_best_warehouse(line.sku_id, line.quantity)
            if warehouse is None:
                for reservation in reservations_created:
                    self._inventory_service.release_stock(
                        reservation.sku_id, reservation.warehouse_id, reservation.quantity
                    )
                    self._reservation_repo.save(
                        replace(reservation, status=ReservationStatus.RELEASED)
                    )
                logger.warning(
                    "allocation failed for order %s: no warehouse has stock for sku %s",
                    order.id,
                    line.sku_id,
                )
                return replace(order, status=OrderStatus.FAILED)

            self._inventory_service.reserve_stock(line.sku_id, warehouse.id, line.quantity)
            reservation = Reservation(
                id=str(uuid4()),
                order_id=order.id,
                sku_id=line.sku_id,
                warehouse_id=warehouse.id,
                quantity=line.quantity,
                status=ReservationStatus.ACTIVE,
                created_at=datetime.utcnow(),
                expires_at=datetime.utcnow() + timedelta(minutes=RESERVATION_TTL_MINUTES),
            )
            self._reservation_repo.save(reservation)
            reservations_created.append(reservation)

        shipment = Shipment(
            id=str(uuid4()),
            order_id=order.id,
            warehouse_id=reservations_created[0].warehouse_id,
            status=ShipmentStatus.PENDING,
            created_at=datetime.utcnow(),
        )
        self._shipment_repo.save(shipment)

        logger.info(
            "order %s allocated: %d line(s), shipment %s",
            order.id,
            len(order.lines),
            shipment.id,
        )
        return replace(order, status=OrderStatus.ALLOCATED)

    def _find_best_warehouse(self, sku_id: str, quantity: int) -> Optional[Warehouse]:
        # Predates InventoryRecord.quantity_reserved bookkeeping: allocation
        # needs "active reservations only", so it recomputes committed stock
        # from the reservation log per warehouse instead of trusting the
        # maintained counter. Fine at a handful of warehouses/reservations.
        for warehouse in self._warehouse_repo.list_all():
            record = self._inventory_repo.get_by_sku_and_warehouse(sku_id, warehouse.id)
            if record is None:
                continue
            committed = self._committed_quantity(sku_id, warehouse.id)
            if record.quantity_on_hand - committed >= quantity:
                return warehouse
        return None

    def _committed_quantity(self, sku_id: str, warehouse_id: str) -> int:
        total = 0
        for reservation in self._reservation_repo.list_all():
            if (
                reservation.sku_id == sku_id
                and reservation.warehouse_id == warehouse_id
                and reservation.status == ReservationStatus.ACTIVE
            ):
                total += reservation.quantity
        return total

    def _expire_stale_reservations(self) -> None:
        now = datetime.utcnow()
        for reservation in self._reservation_repo.list_all():
            if reservation.status == ReservationStatus.ACTIVE and reservation.expires_at < now:
                self._inventory_service.release_expired_reservation_stock(
                    reservation.sku_id, reservation.warehouse_id, reservation.quantity
                )
                self._reservation_repo.save(replace(reservation, status=ReservationStatus.EXPIRED))
