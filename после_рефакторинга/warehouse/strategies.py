from decimal import Decimal

from warehouse.models import Catalog

TAX_RATE = Decimal("0.08")


def no_discount(subtotal: Decimal, _catalog: Catalog) -> Decimal:
    return Decimal("0")


def percent_discount(subtotal: Decimal, _catalog: Catalog, percent: Decimal) -> Decimal:
    return subtotal * percent


DISCOUNTS: dict[str, object] = {
    "none": no_discount,
    "SAVE10": lambda subtotal, catalog: percent_discount(
        subtotal, catalog, Decimal("0.10")
    ),
    "SAVE20": lambda subtotal, catalog: percent_discount(
        subtotal, catalog, Decimal("0.20")
    ),
    "STUDENT": lambda subtotal, catalog: percent_discount(
        subtotal, catalog, Decimal("0.15")
    ),
    "VIP": lambda subtotal, catalog: percent_discount(
        subtotal, catalog, Decimal("0.25")
    ),
}

SHIPPING_COSTS: dict[str, Decimal] = {
    "standard": Decimal("9.99"),
    "express": Decimal("24.99"),
    "overnight": Decimal("49.99"),
    "pickup": Decimal("0"),
}
