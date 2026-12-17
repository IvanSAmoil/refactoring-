from decimal import ROUND_HALF_UP, Decimal

from warehouse.models import Catalog, InventoryItem, Order, OrderLine
from warehouse.strategies import DISCOUNTS, SHIPPING_COSTS, TAX_RATE

MONEY = Decimal("0.01")
LOW_STOCK_LIMIT = 5


class WarehouseError(ValueError):
    pass


class BillingService:
    def __init__(self, catalog: Catalog) -> None:
        self.catalog = catalog
        self.orders: list[Order] = []

    def add_order(
        self,
        customer: str,
        items: list[dict[str, object]],
        discount_code: str = "none",
        shipping_method: str = "standard",
    ) -> Order:
        if not customer.strip():
            raise WarehouseError("Customer is required")
        if not items:
            raise WarehouseError("At least one item is required")
        if discount_code not in DISCOUNTS:
            raise WarehouseError("Unknown discount code")
        if shipping_method not in SHIPPING_COSTS:
            raise WarehouseError("Unknown shipping method")

        lines = self._prepare_lines(items)
        merchandise_subtotal = sum(
            (line.price * line.quantity for line in lines),
            start=Decimal("0"),
        )
        discount_strategy = DISCOUNTS[discount_code]
        discount = discount_strategy(
            merchandise_subtotal,
            self.catalog,
        )
        discounted_subtotal = merchandise_subtotal - discount
        tax = discounted_subtotal * TAX_RATE
        shipping = SHIPPING_COSTS[shipping_method]
        total = discounted_subtotal + tax + shipping

        order = Order(
            customer=customer.strip(),
            items=lines,
            subtotal=discounted_subtotal.quantize(MONEY, rounding=ROUND_HALF_UP),
            tax=tax.quantize(MONEY, rounding=ROUND_HALF_UP),
            shipping=shipping.quantize(MONEY, rounding=ROUND_HALF_UP),
            total=total.quantize(MONEY, rounding=ROUND_HALF_UP),
            discount_code=discount_code,
            shipping_method=shipping_method,
        )
        self._reserve_lines(lines)
        self.orders.append(order)
        return order

    def restock(self, name: str, quantity: int) -> bool:
        normalized_name = normalize_item_name(name)
        if normalized_name not in self.catalog.items:
            raise WarehouseError("Unknown item")
        if quantity <= 0:
            raise WarehouseError("Quantity must be positive")

        item = self.catalog.items[normalized_name]
        self.catalog.items[normalized_name] = InventoryItem(
            name=item.name,
            price=item.price,
            stock=item.stock + quantity,
        )
        return True

    def low_stock_report(self) -> list[tuple[str, int]]:
        return [
            (item.name, item.stock)
            for item in self.catalog.items.values()
            if item.stock <= LOW_STOCK_LIMIT
        ]

    def find_order(self, customer: str) -> list[Order]:
        customer_name = customer.lower().strip()
        return [
            order for order in self.orders if order.customer.lower() == customer_name
        ]

    def _prepare_lines(self, items: list[dict[str, object]]) -> list[OrderLine]:
        lines: list[OrderLine] = []
        for item in items:
            name = normalize_item_name(str(item.get("name", "")))
            try:
                quantity = int(item.get("quantity", 0))
            except (TypeError, ValueError) as error:
                raise WarehouseError("Invalid item") from error

            inventory_item = self.catalog.items.get(name)
            if inventory_item is None:
                raise WarehouseError(f"Unknown item: {name}")
            if quantity <= 0:
                raise WarehouseError("Quantity must be positive")
            if quantity > inventory_item.stock:
                raise WarehouseError("Not enough stock")
            lines.append(
                OrderLine(
                    name=name,
                    quantity=quantity,
                    price=inventory_item.price,
                )
            )
        return lines

    def _reserve_lines(self, lines: list[OrderLine]) -> None:
        for line in lines:
            item = self.catalog.items[line.name]
            self.catalog.items[line.name] = InventoryItem(
                name=item.name,
                price=item.price,
                stock=item.stock - line.quantity,
            )


def normalize_item_name(name: str) -> str:
    return name.lower().strip()
