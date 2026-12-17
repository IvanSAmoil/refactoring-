import json
from decimal import Decimal
from pathlib import Path

from warehouse.models import Order, OrderLine


class JsonOrderStorage:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def save(self, orders: list[Order]) -> None:
        with self.path.open("w", encoding="utf-8") as file:
            json.dump([order.to_dict() for order in orders], file, indent=2)

    def load(self) -> list[Order]:
        if not self.path.exists():
            return []

        with self.path.open("r", encoding="utf-8") as file:
            raw_orders = json.load(file)

        return [
            Order(
                customer=row["customer"],
                items=[
                    OrderLine(
                        name=line["name"],
                        quantity=line["quantity"],
                        price=Decimal(line["price"]),
                    )
                    for line in row["items"]
                ],
                subtotal=Decimal(row["subtotal"]),
                tax=Decimal(row["tax"]),
                shipping=Decimal(row["shipping"]),
                total=Decimal(row["total"]),
                discount_code=row["discount_code"],
                shipping_method=row["shipping_method"],
            )
            for row in raw_orders
        ]
