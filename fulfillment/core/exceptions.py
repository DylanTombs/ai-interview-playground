"""Domain exceptions.

Only inventory_service consistently raises typed exceptions. order_service
and allocation_service predate this convention in places and still signal
failure via return values (None / an order with FAILED status) — see the
TODO comments in those modules. Left as-is rather than papering over it,
since deciding how (and whether) to unify it is part of the exercise.
"""


class FulfillmentError(Exception):
    pass


class InsufficientStockError(FulfillmentError):
    def __init__(self, sku_id: str, requested: int, available: int):
        self.sku_id = sku_id
        self.requested = requested
        self.available = available
        super().__init__(
            f"Insufficient stock for sku={sku_id}: requested={requested}, available={available}"
        )


class SkuNotFoundError(FulfillmentError):
    def __init__(self, sku_id: str):
        self.sku_id = sku_id
        super().__init__(f"Unknown sku: {sku_id}")


class WarehouseNotFoundError(FulfillmentError):
    def __init__(self, warehouse_id: str):
        self.warehouse_id = warehouse_id
        super().__init__(f"Unknown warehouse: {warehouse_id}")


class OrderNotFoundError(FulfillmentError):
    def __init__(self, order_id: str):
        self.order_id = order_id
        super().__init__(f"Unknown order: {order_id}")
