#!/usr/bin/env python3
"""Inventory manager for a (fictional) general store.

Run the demo with:  python inventory.py
"""

import math

CURRENCY = "PKR"
DEFAULT_LOW_STOCK_THRESHOLD = 5


class InventoryError(ValueError):
    """Raised when an inventory operation is rejected by a guard."""


# ---------------------------------------------------------------------------
# SAMPLE DATA: invented products for the fictional "Gulmohar General Store".
# One dictionary per product, so every field travels together with its item.
# Prices are in PKR.
# ---------------------------------------------------------------------------
inventory = [
    {"sku": "GRC-001", "name": "Basmati Rice 5kg",       "category": "Grocery",       "price": 1850.00, "stock": 40},
    {"sku": "GRC-002", "name": "Cooking Oil 1L",         "category": "Grocery",       "price": 620.00,  "stock": 3},
    {"sku": "GRC-003", "name": "Black Tea 200g",         "category": "Grocery",       "price": 480.00,  "stock": 25},
    {"sku": "GRC-004", "name": "Brown Sugar 1kg",        "category": "Grocery",       "price": 190.00,  "stock": 60},
    {"sku": "HSH-001", "name": "Dish Soap 500ml",        "category": "Household",     "price": 260.00,  "stock": 18},
    {"sku": "HSH-002", "name": "Laundry Powder 1kg",     "category": "Household",     "price": 450.00,  "stock": 5},
    {"sku": "HSH-003", "name": "LED Bulb 12W",           "category": "Household",     "price": 350.00,  "stock": 0},
    {"sku": "STN-001", "name": "A4 Notebook 200 Pages",  "category": "Stationery",    "price": 220.00,  "stock": 35},
    {"sku": "STN-002", "name": "Gel Pen Pack of 10",     "category": "Stationery",    "price": 300.00,  "stock": 4},
    {"sku": "STN-003", "name": "Desk Stapler",           "category": "Stationery",    "price": 540.00,  "stock": 12},
    {"sku": "PCR-001", "name": "Hand Soap Bar",          "category": "Personal Care", "price": 95.50,   "stock": 80},
    {"sku": "PCR-002", "name": "Soft Toothbrush",        "category": "Personal Care", "price": 150.00,  "stock": 7},
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _clean_sku(sku):
    """SKUs are compared case-insensitively and stored in upper case."""
    if not isinstance(sku, str) or not sku.strip():
        raise InventoryError("SKU must be a non-empty text value.")
    return sku.strip().upper()


def _find_product(sku):
    """Return the product dict for a SKU, or None if it doesn't exist."""
    sku = _clean_sku(sku)
    for product in inventory:
        if product["sku"] == sku:
            return product
    return None


def format_pkr(paisa):
    """Format an integer number of paisa as 'PKR 1,234.56' (no float errors)."""
    rupees, paise = divmod(paisa, 100)
    return f"{CURRENCY} {rupees:,}.{paise:02d}"


# ---------------------------------------------------------------------------
# Core functions
# ---------------------------------------------------------------------------
def add_product(sku, name, category, price, stock=0):
    """Add a new product. Rejects duplicate SKUs and invalid values."""
    sku = _clean_sku(sku)
    if _find_product(sku) is not None:
        raise InventoryError(
            f"Cannot add '{name}': SKU {sku} already exists "
            f"({_find_product(sku)['name']}). Use update_stock() to change its stock."
        )
    if not isinstance(name, str) or not name.strip():
        raise InventoryError("Product name must not be empty.")
    if not isinstance(category, str) or not category.strip():
        raise InventoryError("Category must not be empty.")
    if not _is_number(price) or price <= 0:
        raise InventoryError("Price must be a positive number.")
    if not _is_int(stock) or stock < 0:
        raise InventoryError("Stock must be a whole number, zero or more.")

    product = {
        "sku": sku,
        "name": name.strip(),
        "category": category.strip(),
        "price": round(float(price), 2),
        "stock": stock,
    }
    inventory.append(product)
    return product


def update_stock(sku, quantity_change):
    """Change stock by a positive (restock) or negative (sale) whole number.

    Stock can never drop below zero. Returns the new stock level.
    """
    if not _is_int(quantity_change):
        raise InventoryError("Quantity change must be a whole number (e.g. 10 or -3).")
    product = _find_product(sku)
    if product is None:
        raise InventoryError(f"No product found with SKU {_clean_sku(sku)}.")

    new_stock = product["stock"] + quantity_change
    if new_stock < 0:
        raise InventoryError(
            f"Cannot sell {-quantity_change} x {product['name']} ({product['sku']}): "
            f"only {product['stock']} in stock. Stock left unchanged."
        )
    product["stock"] = new_stock
    return new_stock


def search_products(keyword):
    """Case-insensitive partial match on product name. Blank keyword -> no results."""
    if not isinstance(keyword, str):
        raise InventoryError("Search keyword must be text.")
    needle = keyword.strip().casefold()
    if not needle:
        return []
    return [p for p in inventory if needle in p["name"].casefold()]


def low_stock_report(threshold=DEFAULT_LOW_STOCK_THRESHOLD):
    """Products with stock <= threshold, sorted by stock (lowest first)."""
    if not _is_int(threshold) or threshold < 0:
        raise InventoryError("Threshold must be a whole number, zero or more.")
    low = [p for p in inventory if p["stock"] <= threshold]
    return sorted(low, key=lambda p: (p["stock"], p["name"]))


def inventory_value():
    """Total value of stock on hand (price x stock), formatted as PKR."""
    total_paisa = sum(round(p["price"] * 100) * p["stock"] for p in inventory)
    return format_pkr(total_paisa)


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------
def print_products(products):
    if not products:
        print("  (no products)")
        return
    name_w = max(len("Name"), *(len(p["name"]) for p in products))
    cat_w = max(len("Category"), *(len(p["category"]) for p in products))
    price_w = max(len("Price"), *(len(f"{p['price']:,.2f}") for p in products))
    header = (f"  {'SKU':<8} {'Name':<{name_w}}  {'Category':<{cat_w}}  "
              f"{'Price':>{price_w}}  {'Stock':>5}")
    print(header)
    print("  " + "-" * (len(header) - 2))
    for p in products:
        print(f"  {p['sku']:<8} {p['name']:<{name_w}}  {p['category']:<{cat_w}}  "
              f"{p['price']:>{price_w},.2f}  {p['stock']:>5}")


def section(title):
    print(f"\n{'=' * 64}\n{title}\n{'=' * 64}")


def attempt(description, func, *args, **kwargs):
    """Run an operation that is EXPECTED to be rejected and show the guard working."""
    print(f"\n> {description}")
    try:
        func(*args, **kwargs)
    except InventoryError as err:
        print(f"  [BLOCKED] {err}")
    else:
        print("  [!] Guard failed: the operation was accepted.")


def main():
    print("Gulmohar General Store: inventory demo (all prices in PKR)")

    section("1. Starting inventory")
    print_products(inventory)
    print(f"\nStock value on hand: {inventory_value()}")

    section("2. Normal operations")
    new = add_product("GRC-005", "Red Lentils 1kg", "Grocery", 340, 22)
    print(f"Added {new['sku']} - {new['name']} ({new['stock']} in stock)")
    print(f"Sold 6 x Basmati Rice 5kg -> stock now {update_stock('GRC-001', -6)}")
    print(f"Restocked LED Bulb 12W +30 -> stock now {update_stock('HSH-003', 30)}")
    print(f"Sold 3 x Cooking Oil 1L -> stock now {update_stock('grc-002', -3)}  (lowercase SKU works)")

    section("3. Searching (case-insensitive, partial match)")
    for keyword in ("SOAP", "  pen", "bulb", "unicorn"):
        results = search_products(keyword)
        print(f"\nsearch_products('{keyword}') -> {len(results)} match(es)")
        if results:
            print_products(results)

    section("4. Low-stock report")
    print("Threshold 5 (default):")
    print_products(low_stock_report())
    print("\nThreshold 10:")
    print_products(low_stock_report(10))

    section("5. Guards: these operations SHOULD be rejected")
    attempt("Add a product with an existing SKU (GRC-001)",
            add_product, "GRC-001", "Another Rice Bag", "Grocery", 999, 10)
    attempt("Same duplicate, sneaky lowercase + spaces ('  grc-001 ')",
            add_product, "  grc-001 ", "Another Rice Bag", "Grocery", 999, 10)
    attempt("Oversell: 50 x Gel Pen Pack of 10 (only 4 in stock)",
            update_stock, "STN-002", -50)
    attempt("Sell from a product that doesn't exist (XXX-999)",
            update_stock, "XXX-999", -1)
    attempt("Add a product with a negative price",
            add_product, "GRC-006", "Mystery Item", "Grocery", -50, 1)
    attempt("Change stock by a non-whole amount (2.5)",
            update_stock, "GRC-001", 2.5)
    print(f"\nProof nothing changed: Gel Pen stock is still "
          f"{_find_product('STN-002')['stock']}, and GRC-001 is still "
          f"'{_find_product('GRC-001')['name']}'.")

    section("6. Final state")
    print_products(inventory)
    print(f"\nTotal stock value on hand: {inventory_value()}")


if __name__ == "__main__":
    main()
