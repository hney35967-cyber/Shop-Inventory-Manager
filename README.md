# Shop Inventory Manager

A small Python 3 module for tracking products and stock. No extra packages needed.

## How to run

```bash
python inventory.py
```

This runs a demo that tells a story: the starting inventory, normal operations (add, sell, restock), searching, a low-stock report, and finally a set of **deliberately invalid operations** (duplicate SKU, overselling, unknown SKU, bad values) that are blocked, with proof that nothing changed.

## Functions

| Function | What it does |
|---|---|
| `add_product(sku, name, category, price, stock=0)` | Adds a product. Rejects a duplicate SKU (case- and whitespace-insensitive), empty names, non-positive prices and invalid stock. |
| `update_stock(sku, quantity_change)` | Adds or removes stock. Never lets stock go below zero; an oversell raises an error and leaves stock unchanged. |
| `search_products(keyword)` | Case-insensitive partial match on the product name (`"SOAP"` finds `Dish Soap 500ml`). |
| `low_stock_report(threshold=5)` | Every product at or below the threshold, sorted by stock ascending. |
| `inventory_value()` | Total of price x stock, formatted like `PKR 135,280.00`. |

Rejected operations raise `InventoryError` (a `ValueError`) with a plain-English message, so callers can catch it and show it to a user.

## Data structure: a list of dictionaries

```python
inventory = [
    {"sku": "GRC-001", "name": "Basmati Rice 5kg", "category": "Grocery",
     "price": 1850.00, "stock": 40},
    ...
]
```

**Why this shape?**

- **One record per product.** Name, price and stock live together in one dictionary, so they can never fall out of sync the way parallel lists (`names = []`, `prices = []`) can after an insert or delete.
- **Self-describing fields.** `product["stock"]` is clearer than `stocks[3]`, and adding a new field (say `supplier`) doesn't disturb existing code.
- **Easy to work with.** Searching, filtering and sorting are one-line list comprehensions or `sorted(...)` calls, and the shape maps directly to JSON for saving later.
- **All changes go through guarded functions**, so the rules (no duplicate SKUs, no negative stock) live in one place.

## Design notes

- Money is totalled in whole paisa (integers) before formatting, so floating-point rounding never skews the PKR total.
- SKUs are normalised to upper case, so `grc-001` and `GRC-001` are the same product.

## Weakness of this approach

**Data is lost when the program exits.** The inventory lives only in memory, so every run starts from the sample data and any sales or restocks vanish. Saving to and loading from a file (JSON or a database) is the natural next step, which is what Day 3 will address.

A secondary weakness: looking up a product by SKU means scanning the whole list (O(n)). That's fine for dozens of products, but a dictionary keyed by SKU would be faster for thousands.
