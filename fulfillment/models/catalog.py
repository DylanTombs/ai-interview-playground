"""Reference data: products and warehouse locations."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Sku:
    id: str
    name: str
    unit_price_cents: int


@dataclass(frozen=True)
class Warehouse:
    id: str
    name: str
    region: str
