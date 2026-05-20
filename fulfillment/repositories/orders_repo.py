"""In-memory repositories for orders and the records their allocation creates."""
from typing import Dict, List, Optional

from fulfillment.models.fulfillment import Reservation, Shipment
from fulfillment.models.order import Order
from fulfillment.repositories.base import Repository


class OrderRepository(Repository[Order]):
    def __init__(self) -> None:
        self._orders: Dict[str, Order] = {}

    def get(self, entity_id: str) -> Optional[Order]:
        return self._orders.get(entity_id)

    def list_all(self) -> List[Order]:
        return list(self._orders.values())

    def save(self, entity: Order) -> Order:
        self._orders[entity.id] = entity
        return entity

    def delete(self, entity_id: str) -> None:
        self._orders.pop(entity_id, None)


class ReservationRepository(Repository[Reservation]):
    def __init__(self) -> None:
        self._reservations: Dict[str, Reservation] = {}

    def get(self, entity_id: str) -> Optional[Reservation]:
        return self._reservations.get(entity_id)

    def list_all(self) -> List[Reservation]:
        return list(self._reservations.values())

    def list_by_order(self, order_id: str) -> List[Reservation]:
        return [r for r in self._reservations.values() if r.order_id == order_id]

    def save(self, entity: Reservation) -> Reservation:
        self._reservations[entity.id] = entity
        return entity

    def delete(self, entity_id: str) -> None:
        self._reservations.pop(entity_id, None)


class ShipmentRepository(Repository[Shipment]):
    def __init__(self) -> None:
        self._shipments: Dict[str, Shipment] = {}

    def get(self, entity_id: str) -> Optional[Shipment]:
        return self._shipments.get(entity_id)

    def list_all(self) -> List[Shipment]:
        return list(self._shipments.values())

    def save(self, entity: Shipment) -> Shipment:
        self._shipments[entity.id] = entity
        return entity

    def delete(self, entity_id: str) -> None:
        self._shipments.pop(entity_id, None)
