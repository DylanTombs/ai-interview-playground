import pytest

from fulfillment.models.inventory import InventoryRecord
from fulfillment.models.order import Order, OrderLine, OrderStatus


def test_inventory_record_quantity_available():
    record = InventoryRecord(
        sku_id="sku-widget", warehouse_id="wh-east", quantity_on_hand=50, quantity_reserved=12
    )
    assert record.quantity_available == 38


def test_inventory_record_is_immutable():
    record = InventoryRecord(
        sku_id="sku-widget", warehouse_id="wh-east", quantity_on_hand=50, quantity_reserved=0
    )
    with pytest.raises(Exception):
        record.quantity_on_hand = 100  # type: ignore[misc]


def test_order_defaults_to_pending():
    order = Order(
        id="order-1",
        customer_id="cust-1",
        lines=(OrderLine(sku_id="sku-widget", quantity=2),),
    )
    assert order.status == OrderStatus.PENDING
    assert order.lines[0].quantity == 2
