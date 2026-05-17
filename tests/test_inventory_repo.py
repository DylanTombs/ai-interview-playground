from fulfillment.models.inventory import InventoryRecord
from fulfillment.repositories.inventory_repo import InventoryRepository


def test_save_and_get_by_sku_and_warehouse():
    repo = InventoryRepository()
    record = InventoryRecord(
        sku_id="sku-widget", warehouse_id="wh-east", quantity_on_hand=10, quantity_reserved=0
    )
    repo.save(record)

    fetched = repo.get_by_sku_and_warehouse("sku-widget", "wh-east")
    assert fetched == record


def test_get_by_sku_and_warehouse_missing_returns_none():
    repo = InventoryRepository()
    assert repo.get_by_sku_and_warehouse("sku-missing", "wh-east") is None


def test_list_by_sku_filters_across_warehouses():
    repo = InventoryRepository()
    repo.save(InventoryRecord("sku-widget", "wh-east", 10, 0))
    repo.save(InventoryRecord("sku-widget", "wh-west", 5, 0))
    repo.save(InventoryRecord("sku-gadget", "wh-east", 7, 0))

    results = repo.list_by_sku("sku-widget")
    assert {r.warehouse_id for r in results} == {"wh-east", "wh-west"}


def test_save_replaces_existing_record_for_same_key():
    repo = InventoryRepository()
    repo.save(InventoryRecord("sku-widget", "wh-east", 10, 0))
    repo.save(InventoryRecord("sku-widget", "wh-east", 10, 4))

    fetched = repo.get_by_sku_and_warehouse("sku-widget", "wh-east")
    assert fetched.quantity_reserved == 4
