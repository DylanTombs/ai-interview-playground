"""Downstream fulfillment records: stock holds and shipments."""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class ReservationStatus(str, Enum):
    ACTIVE = "active"
    EXPIRED = "expired"
    FULFILLED = "fulfilled"
    RELEASED = "released"


@dataclass(frozen=True)
class Reservation:
    id: str
    order_id: str
    sku_id: str
    warehouse_id: str
    quantity: int
    status: ReservationStatus
    created_at: datetime
    expires_at: datetime


class ShipmentStatus(str, Enum):
    PENDING = "pending"
    DISPATCHED = "dispatched"
    DELIVERED = "delivered"


@dataclass(frozen=True)
class Shipment:
    id: str
    order_id: str
    warehouse_id: str
    status: ShipmentStatus
    created_at: datetime
