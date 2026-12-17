from decimal import Decimal

from warehouse.models import Catalog, InventoryItem
from warehouse.services import BillingService, WarehouseError


def default_catalog() -> Catalog:
    return Catalog(
        items={
            "laptop": InventoryItem("laptop", Decimal("750"), 10),
            "mouse": InventoryItem("mouse", Decimal("25"), 30),
            "keyboard": InventoryItem("keyboard", Decimal("60"), 20),
            "monitor": InventoryItem("monitor", Decimal("220"), 8),
        }
    )


def run_cli() -> None:
    service = BillingService(default_catalog())
    print("Warehouse Billing System")
    print("Commands: add, restock, report, orders, quit")

    while True:
        command = input("> ").lower().strip()
        if command == "quit":
            break
        if command == "report":
            print(service.low_stock_report())
        elif command == "orders":
            print([order.to_dict() for order in service.orders])
        elif command == "restock":
            try:
                name = input("Item: ")
                quantity = int(input("Quantity: "))
                service.restock(name, quantity)
            except (WarehouseError, ValueError) as error:
                print(error)
        elif command == "add":
            try:
                customer = input("Customer: ")
                name = input("Item: ").lower().strip()
                quantity = int(input("Quantity: "))
                shipping = input("Shipping [standard]: ").lower().strip() or "standard"
                discount = input("Discount [none]: ").strip() or "none"
                order = service.add_order(
                    customer,
                    [{"name": name, "quantity": quantity}],
                    discount,
                    shipping,
                )
                print(order.to_dict())
            except (WarehouseError, ValueError) as error:
                print(error)
        else:
            print("Unknown command")
