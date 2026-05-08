"""Customer orders and their line items."""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Tuple


class OrderStatus(str, Enum):
    PENDING = "pending"
    ALLOCATED = "allocated"
    SHIPPED = "shipped"
    CANCELLED = "cancelled"
    FAILED = "failed"


@dataclass(frozen=True)
class OrderLine:
    sku_id: str
    quantity: int


@dataclass(frozen=True)
class Order:
    id: str
    customer_id: str
    lines: Tuple[OrderLine, ...]
    status: OrderStatus = OrderStatus.PENDING
    created_at: datetime = field(default_factory=datetime.utcnow)
