import pytest

from fulfillment.core.cache import AvailabilityCache
from fulfillment.core.exceptions import InsufficientStockError, SkuNotFoundError
from fulfillment.models.inventory import InventoryRecord
from fulfillment.repositories.inventory_repo import InventoryRepository
from fulfillment.services.inventory_service import InventoryService


@pytest.fixture
def service():
    repo = InventoryRepository()
    repo.save(InventoryRecord("sku-widget", "wh-east", quantity_on_hand=20, quantity_reserved=0))
    return InventoryService(repo, AvailabilityCache())


def test_get_available_quantity_for_unknown_pair_is_zero(service):
    assert service.get_available_quantity("sku-missing", "wh-east") == 0


def test_reserve_stock_reduces_availability(service):
    service.reserve_stock("sku-widget", "wh-east", 5)
    assert service.get_available_quantity("sku-widget", "wh-east") == 15


def test_reserve_stock_raises_when_insufficient(service):
    with pytest.raises(InsufficientStockError):
        service.reserve_stock("sku-widget", "wh-east", 999)


def test_release_stock_restores_availability(service):
    service.reserve_stock("sku-widget", "wh-east", 5)
    service.release_stock("sku-widget", "wh-east", 5)
    assert service.get_available_quantity("sku-widget", "wh-east") == 20


def test_release_stock_on_unknown_sku_raises(service):
    with pytest.raises(SkuNotFoundError):
        service.release_stock("sku-missing", "wh-east", 1)


def test_available_quantity_is_cached_until_invalidated(service):
    first = service.get_available_quantity("sku-widget", "wh-east")
    cached = service._cache.get("sku-widget", "wh-east")
    assert cached == first

    service.reserve_stock("sku-widget", "wh-east", 3)
    assert service._cache.get("sku-widget", "wh-east") is None
