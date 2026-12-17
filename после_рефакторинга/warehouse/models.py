from dataclasses import dataclass, field
from decimal import Decimal


@dataclass(frozen=True)
class InventoryItem:
    name: str
    price: Decimal
    stock: int


@dataclass(frozen=True)
class OrderLine:
    name: str
    quantity: int
    price: Decimal


@dataclass
class Order:
    customer: str
    items: list[OrderLine]
    subtotal: Decimal
    tax: Decimal
    shipping: Decimal
    total: Decimal
    discount_code: str
    shipping_method: str

    def to_dict(self) -> dict[str, object]:
        return {
            "customer": self.customer,
            "items": [
                {
                    "name": line.name,
                    "quantity": line.quantity,
                    "price": str(line.price),
                }
                for line in self.items
            ],
            "subtotal": str(self.subtotal),
            "tax": str(self.tax),
            "shipping": str(self.shipping),
            "total": str(self.total),
            "discount_code": self.discount_code,
            "shipping_method": self.shipping_method,
        }


@dataclass
class Catalog:
    items: dict[str, InventoryItem] = field(default_factory=dict)
