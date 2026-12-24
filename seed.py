"""Build the test database, with defects planted on purpose.

Every defect is listed in DEFECTS so the checks have something to find and the
tests can prove each check catches the thing it is meant to catch.
"""
import sqlite3
from pathlib import Path

DB = Path("results/shop.db")

DEFECTS = [
    "order 1003 has a total that does not match its items",
    "order 1004 has a NULL total although it has items",
    "order 1005 is paid with no payment row",
    "order 1006 has a payment for more than the order total",
    "customer 2 has two orders with the same external reference in items",
    "order 1007 is refunded but the refund is larger than the payment",
    "order 1008 has a placed_at in the future",
    "customer 3 exists with no orders at all",
    "order 1009 has the same sku on two lines",
    "order 1010 has an item with quantity 0",
]

CUSTOMERS = [
    (1, "a@example.test", "2026-11-01"),
    (2, "b@example.test", "2026-11-03"),
    (3, "c@example.test", "2026-11-04"),
]

ORDERS = [
    (1001, 1, "paid", 4500, "2026-11-05"),
    (1002, 1, "paid", 2200, "2026-11-06"),
    (1003, 2, "paid", 5000, "2026-11-07"),      # items add up to 4900
    (1004, 2, "paid", None, "2026-11-08"),      # NULL total, items present
    (1005, 2, "paid", 3300, "2026-11-09"),      # no payment row
    (1006, 1, "paid", 1500, "2026-11-10"),      # payment is 1800
    (1007, 1, "refunded", 2000, "2026-11-11"),  # refund 2500 of a 2000 payment
    (1008, 2, "paid", 900, "2099-01-01"),       # future date
    (1009, 1, "paid", 2000, "2026-11-12"),      # same sku twice
    (1010, 1, "paid", 0, "2026-11-13"),         # quantity 0
]

ITEMS = [
    (1, 1001, "SKU-A", 1, 3000), (2, 1001, "SKU-B", 1, 1500),
    (3, 1002, "SKU-A", 2, 1100),
    (4, 1003, "SKU-C", 1, 4900),
    (5, 1004, "SKU-D", 1, 2500),
    (6, 1005, "SKU-E", 1, 3300),
    (7, 1006, "SKU-F", 1, 1500),
    (8, 1007, "SKU-G", 1, 2000),
    (9, 1008, "SKU-H", 1, 900),
    (10, 1009, "SKU-I", 1, 1000), (11, 1009, "SKU-I", 1, 1000),
    (12, 1010, "SKU-J", 0, 0),
]

PAYMENTS = [
    (1, 1001, 4500, "2026-11-05"), (2, 1002, 2200, "2026-11-06"),
    (3, 1003, 5000, "2026-11-07"), (4, 1004, 0, "2026-11-08"),
    (5, 1006, 1800, "2026-11-10"), (6, 1007, 2000, "2026-11-11"),
    (7, 1008, 900, "2099-01-01"), (8, 1009, 2000, "2026-11-12"),
    (9, 1010, 0, "2026-11-13"),
]

REFUNDS = [(1, 6, 2500, "2026-11-12")]


def build(path: Path = DB) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    con = sqlite3.connect(path)
    con.executescript(Path("schema.sql").read_text())
    con.executemany("INSERT INTO customers VALUES (?,?,?)", CUSTOMERS)
    con.executemany("INSERT INTO orders VALUES (?,?,?,?,?)", ORDERS)
    con.executemany("INSERT INTO order_items VALUES (?,?,?,?,?)", ITEMS)
    con.executemany("INSERT INTO payments VALUES (?,?,?,?)", PAYMENTS)
    con.executemany("INSERT INTO refunds VALUES (?,?,?,?)", REFUNDS)
    con.commit()
    con.close()
    return path


if __name__ == "__main__":
    print(f"built {build()}")
