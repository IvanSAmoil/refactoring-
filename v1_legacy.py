import json
import os

ORDERS_FILE = "orders.json"
LOW_STOCK_LIMIT = 5
INVENTORY = {
    "laptop": {"price": 750.0, "stock": 10},
    "mouse": {"price": 25.0, "stock": 30},
    "keyboard": {"price": 60.0, "stock": 20},
    "monitor": {"price": 220.0, "stock": 8},
}
ORDERS = []


def add_order(customer, items=[], discount_code="none", shipping="standard"):
    if not customer:
        print("Customer is required")
        return None
    if not isinstance(items, list) or len(items) == 0:
        print("At least one item is required")
        return None

    subtotal = 0.0
    prepared_items = []
    for item in items:
        try:
            name = item["name"].lower().strip()
            quantity = int(item["quantity"])
        except:
            print("Invalid item")
            return None

        if name not in INVENTORY:
            print("Unknown item: " + name)
            return None
        if quantity <= 0:
            print("Quantity must be positive")
            return None
        if quantity > INVENTORY[name]["stock"]:
            print("Not enough stock")
            return None

        line_total = INVENTORY[name]["price"] * quantity
        subtotal = subtotal + line_total
        prepared_items.append({"name": name, "quantity": quantity, "price": INVENTORY[name]["price"]})

    discount = 0.0
    if discount_code == "SAVE10":
        discount = subtotal * 0.10
    elif discount_code == "SAVE20":
        discount = subtotal * 0.20
    elif discount_code == "STUDENT":
        discount = subtotal * 0.15
    elif discount_code == "VIP":
        discount = subtotal * 0.25
    elif discount_code == "none":
        discount = 0.0
    else:
        print("Unknown discount code")
        return None

    subtotal = subtotal - discount
    shipping_cost = 0.0
    if shipping == "standard":
        shipping_cost = 9.99
    elif shipping == "express":
        shipping_cost = 24.99
    elif shipping == "overnight":
        shipping_cost = 49.99
    elif shipping == "pickup":
        shipping_cost = 0.0
    else:
        print("Unknown shipping method")
        return None

    tax = subtotal * 0.08
    total = subtotal + tax + shipping_cost
    order = {
        "customer": customer,
        "items": prepared_items,
        "subtotal": round(subtotal, 2),
        "tax": round(tax, 2),
        "shipping": round(shipping_cost, 2),
        "total": round(total, 2),
        "discount_code": discount_code,
        "shipping_method": shipping,
    }

    for item in prepared_items:
        INVENTORY[item["name"]]["stock"] = INVENTORY[item["name"]]["stock"] - item["quantity"]
    ORDERS.append(order)
    save_orders()
    print("Order created:", json.dumps(order))
    return order


def save_orders():
    try:
        with open(ORDERS_FILE, "w", encoding="utf-8") as file:
            json.dump(ORDERS, file)
    except:
        print("Could not save orders")


def load_orders():
    global ORDERS
    if not os.path.exists(ORDERS_FILE):
        ORDERS = []
        return
    try:
        with open(ORDERS_FILE, "r", encoding="utf-8") as file:
            ORDERS = json.load(file)
    except:
        print("Could not load orders")
        ORDERS = []


def find_order(customer):
    results = []
    for order in ORDERS:
        if order["customer"].lower() == customer.lower():
            results.append(order)
    return results


def restock(name, quantity):
    if name not in INVENTORY:
        print("Unknown item")
        return False
    if quantity <= 0:
        print("Quantity must be positive")
        return False
    INVENTORY[name]["stock"] = INVENTORY[name]["stock"] + quantity
    print("Restocked", name)
    return True


def low_stock_report():
    report = []
    for name, data in INVENTORY.items():
        if data["stock"] <= LOW_STOCK_LIMIT:
            report.append((name, data["stock"]))
    return report


def main():
    load_orders()
    print("Warehouse Billing System")
    print("Commands: add, restock, report, orders, quit")
    while True:
        command = input("> ").lower().strip()
        if command == "quit":
            break
        if command == "report":
            print(low_stock_report())
        elif command == "orders":
            print(ORDERS)
        elif command == "restock":
            name = input("Item: ").lower().strip()
            quantity = int(input("Quantity: "))
            restock(name, quantity)
        elif command == "add":
            customer = input("Customer: ")
            name = input("Item: ").lower().strip()
            quantity = int(input("Quantity: "))
            shipping = input("Shipping [standard]: ").lower().strip() or "standard"
            discount = input("Discount [none]: ").strip() or "none"
            add_order(customer, [{"name": name, "quantity": quantity}], discount, shipping)
        else:
            print("Unknown command")


if __name__ == "__main__":
    main()
