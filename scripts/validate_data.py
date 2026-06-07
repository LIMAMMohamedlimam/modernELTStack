"""
Validate source CSVs: row counts, null checks, date ranges, referential integrity.
"""
import csv
from pathlib import Path
from collections import Counter

DATA_DIR = Path(__file__).parent.parent / "data" / "raw"


def load_csv(name):
    with open(DATA_DIR / name) as f:
        return list(csv.DictReader(f))


def check_nulls(rows, name):
    null_counts = Counter()
    for row in rows:
        for k, v in row.items():
            if v == "" or v is None:
                null_counts[k] += 1
    if null_counts:
        print(f"  [WARN] {name} nulls: {dict(null_counts)}")
    else:
        print(f"  [OK]   {name}: no nulls")
    return null_counts


def check_unique(rows, col, name):
    vals = [r[col] for r in rows]
    dupes = len(vals) - len(set(vals))
    if dupes:
        print(f"  [WARN] {name}.{col}: {dupes} duplicate(s)")
    else:
        print(f"  [OK]   {name}.{col}: all unique")


orders = load_csv("orders.csv")
customers = load_csv("customers.csv")
products = load_csv("products.csv")

print("=== Row Counts ===")
print(f"  orders:    {len(orders)}")
print(f"  customers: {len(customers)}")
print(f"  products:  {len(products)}")

print("\n=== Null Checks ===")
check_nulls(orders, "orders")
check_nulls(customers, "customers")
check_nulls(products, "products")

print("\n=== Uniqueness ===")
check_unique(orders, "order_id", "orders")
check_unique(customers, "customer_id", "customers")
check_unique(products, "product_id", "products")

print("\n=== Date Ranges ===")
order_dates = sorted(set(r["order_date"] for r in orders))
print(f"  orders.order_date: {order_dates[0]} → {order_dates[-1]}")

cust_dates = sorted(set(r["created_at"][:10] for r in customers))
print(f"  customers.created_at: {cust_dates[0]} → {cust_dates[-1]}")

print("\n=== Order Status Distribution ===")
status_counts = Counter(r["status"] for r in orders)
for s, c in sorted(status_counts.items()):
    print(f"  {s}: {c} ({c/len(orders)*100:.1f}%)")

print("\n=== Referential Integrity ===")
cust_ids = {r["customer_id"] for r in customers}
prod_ids = {r["product_id"] for r in products}
bad_cust = [r["order_id"] for r in orders if r["customer_id"] not in cust_ids]
bad_prod = [r["order_id"] for r in orders if r["product_id"] not in prod_ids]
print(f"  orders → customers FK violations: {len(bad_cust)}")
print(f"  orders → products FK violations:  {len(bad_prod)}")

print("\n=== Numeric Sanity ===")
prices = [float(r["unit_price"]) for r in orders]
qtys = [int(r["quantity"]) for r in orders]
print(f"  unit_price: min={min(prices):.2f}, max={max(prices):.2f}, avg={sum(prices)/len(prices):.2f}")
print(f"  quantity:   min={min(qtys)}, max={max(qtys)}, avg={sum(qtys)/len(qtys):.1f}")

print("\n=== Validation complete ===")
