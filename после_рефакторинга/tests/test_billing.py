from decimal import Decimal
from pathlib import Path

import pytest

from warehouse.models import Catalog, InventoryItem
from warehouse.services import BillingService, WarehouseError
from warehouse.storage import JsonOrderStorage


@pytest.fixture
def catalog() -> Catalog:
    return Catalog(
        items={
            "mouse": InventoryItem("mouse", Decimal("25"), 30),
            "keyboard": InventoryItem("keyboard", Decimal("60"), 20),
            "laptop": InventoryItem("laptop", Decimal("750"), 10),
            "monitor": InventoryItem("monitor", Decimal("220"), 2),
        }
    )


@pytest.fixture
def service(catalog: Catalog) -> BillingService:
    return BillingService(catalog)


def test_standard_order_without_discount(service: BillingService) -> None:
    order = service.add_order("Alice", [{"name": "mouse", "quantity": 2}])
    assert order.subtotal == Decimal("50.00")
    assert order.tax == Decimal("4.00")
    assert order.shipping == Decimal("9.99")
    assert order.total == Decimal("63.99")


@pytest.mark.parametrize(
    ("code", "discount"),
    [
        ("SAVE10", "5.00"),
        ("SAVE20", "10.00"),
        ("STUDENT", "7.50"),
        ("VIP", "12.50"),
    ],
)
def test_supported_discounts(service: BillingService, code: str, discount: str) -> None:
    order = service.add_order(
        "Bob",
        [{"name": "mouse", "quantity": 2}],
        discount_code=code,
    )
    assert order.subtotal == Decimal("50.00") - Decimal(discount)


@pytest.mark.parametrize(
    ("method", "cost"),
    [
        ("standard", "9.99"),
        ("express", "24.99"),
        ("overnight", "49.99"),
        ("pickup", "0.00"),
    ],
)
def test_shipping_methods(service: BillingService, method: str, cost: str) -> None:
    order = service.add_order(
        "Carol",
        [{"name": "mouse", "quantity": 1}],
        shipping_method=method,
    )
    assert order.shipping == Decimal(cost)


def test_empty_customer_is_rejected(service: BillingService) -> None:
    with pytest.raises(WarehouseError, match="Customer is required"):
        service.add_order("   ", [{"name": "mouse", "quantity": 1}])


def test_empty_items_are_rejected(service: BillingService) -> None:
    with pytest.raises(WarehouseError, match="At least one item"):
        service.add_order("Dana", [])


def test_unknown_item_is_rejected(service: BillingService) -> None:
    with pytest.raises(WarehouseError, match="Unknown item"):
        service.add_order("Dana", [{"name": "phone", "quantity": 1}])


def test_zero_quantity_is_rejected(service: BillingService) -> None:
    with pytest.raises(WarehouseError, match="positive"):
        service.add_order("Dana", [{"name": "mouse", "quantity": 0}])


def test_non_numeric_quantity_is_rejected(service: BillingService) -> None:
    with pytest.raises(WarehouseError, match="Invalid item"):
        service.add_order("Dana", [{"name": "mouse", "quantity": "many"}])


def test_not_enough_stock_is_rejected(service: BillingService) -> None:
    with pytest.raises(WarehouseError, match="Not enough stock"):
        service.add_order("Dana", [{"name": "monitor", "quantity": 3}])


def test_unknown_discount_is_rejected(service: BillingService) -> None:
    with pytest.raises(WarehouseError, match="Unknown discount"):
        service.add_order(
            "Dana",
            [{"name": "mouse", "quantity": 1}],
            discount_code="BAD",
        )


def test_unknown_shipping_is_rejected(service: BillingService) -> None:
    with pytest.raises(WarehouseError, match="Unknown shipping"):
        service.add_order(
            "Dana",
            [{"name": "mouse", "quantity": 1}],
            shipping_method="drone",
        )


def test_stock_is_reserved_after_order(service: BillingService) -> None:
    service.add_order("Eve", [{"name": "mouse", "quantity": 5}])
    assert service.catalog.items["mouse"].stock == 25


def test_restock_and_low_stock_report(
    service: BillingService,
) -> None:
    service.restock("  MONITOR  ", 3)
    assert service.catalog.items["monitor"].stock == 5
    assert ("monitor", 5) in service.low_stock_report()


def test_find_order_is_case_insensitive(service: BillingService) -> None:
    service.add_order("Alice Smith", [{"name": "mouse", "quantity": 1}])
    assert len(service.find_order("alice SMITH")) == 1


def test_json_storage_round_trip(service: BillingService, tmp_path: Path) -> None:
    order = service.add_order("Fay", [{"name": "keyboard", "quantity": 2}])
    storage = JsonOrderStorage(tmp_path / "orders.json")

    storage.save([order])
    loaded = storage.load()

    assert loaded[0].customer == "Fay"
    assert loaded[0].total == order.total
