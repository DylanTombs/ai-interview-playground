"""Order creation and lookup."""
from datetime import datetime
from typing import List, Optional
from uuid import uuid4

from fulfillment.models.order import Order, OrderLine, OrderStatus
from fulfillment.repositories.orders_repo import OrderRepository


class OrderService:
    def __init__(self, order_repo: OrderRepository) -> None:
        self._order_repo = order_repo

    def create_order(self, customer_id: str, lines: List[OrderLine]) -> Optional[Order]:
        if not lines:
            # TODO: unify error handling — inventory_service raises typed
            # exceptions (InsufficientStockError, etc.) for invalid state;
            # this just returns None. Callers need to remember to check.
            return None

        order = Order(
            id=str(uuid4()),
            customer_id=customer_id,
            lines=tuple(lines),
            status=OrderStatus.PENDING,
            created_at=datetime.utcnow(),
        )
        return self._order_repo.save(order)

    def get_order(self, order_id: str) -> Optional[Order]:
        return self._order_repo.get(order_id)

    def list_orders_for_customer(self, customer_id: str) -> List[Order]:
        return [o for o in self._order_repo.list_all() if o.customer_id == customer_id]
