"""
Generate synthetic e-commerce data: orders, customers, products.
Outputs 3 CSVs to data/raw/.
"""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

try:
    from faker import Faker
except ImportError:
    raise SystemExit("Run: pip install faker")

OUTPUT_DIR = Path(__file__).parent.parent / "data" / "raw"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

fake = Faker()
random.seed(42)
Faker.seed(42)

N_CUSTOMERS = 2000
N_PRODUCTS = 200
N_ORDERS = 12000

CATEGORIES = ["Electronics", "Clothing", "Home & Garden", "Sports", "Books", "Toys", "Beauty", "Food"]
STATUSES = ["completed", "completed", "completed", "completed", "pending", "cancelled", "refunded"]
COUNTRIES = ["France", "Germany", "United Kingdom", "Spain", "Italy", "Netherlands", "Belgium", "Switzerland"]

START_DATE = datetime(2023, 1, 1)
END_DATE = datetime(2024, 12, 31)


def random_date(start: datetime, end: datetime) -> datetime:
    return start + timedelta(seconds=random.randint(0, int((end - start).total_seconds())))


# --- Customers ---
customers = []
for i in range(1, N_CUSTOMERS + 1):
    created_at = random_date(START_DATE, END_DATE - timedelta(days=30))
    customers.append({
        "customer_id": f"CUST-{i:05d}",
        "name": fake.name(),
        "email": fake.unique.email(),
        "country": random.choice(COUNTRIES),
        "created_at": created_at.strftime("%Y-%m-%d %H:%M:%S"),
    })

with open(OUTPUT_DIR / "customers.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=customers[0].keys())
    writer.writeheader()
    writer.writerows(customers)

print(f"customers.csv: {len(customers)} rows")


# --- Products ---
products = []
for i in range(1, N_PRODUCTS + 1):
    category = random.choice(CATEGORIES)
    unit_price = round(random.uniform(2.99, 299.99), 2)
    products.append({
        "product_id": f"PROD-{i:04d}",
        "description": fake.bs().title(),
        "category": category,
        "unit_price": unit_price,
    })

with open(OUTPUT_DIR / "products.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=products[0].keys())
    writer.writeheader()
    writer.writerows(products)

print(f"products.csv: {len(products)} rows")


# --- Orders ---
customer_ids = [c["customer_id"] for c in customers]
product_ids = [p["product_id"] for p in products]
product_price = {p["product_id"]: p["unit_price"] for p in products}

# Build customer creation dates so orders can't predate them
customer_created = {c["customer_id"]: datetime.strptime(c["created_at"], "%Y-%m-%d %H:%M:%S") for c in customers}

orders = []
for i in range(1, N_ORDERS + 1):
    customer_id = random.choice(customer_ids)
    product_id = random.choice(product_ids)
    order_date = random_date(customer_created[customer_id], END_DATE)
    quantity = random.randint(1, 10)
    unit_price = product_price[product_id]
    orders.append({
        "order_id": f"ORD-{i:06d}",
        "customer_id": customer_id,
        "product_id": product_id,
        "quantity": quantity,
        "unit_price": unit_price,
        "order_date": order_date.strftime("%Y-%m-%d"),
        "status": random.choice(STATUSES),
    })

with open(OUTPUT_DIR / "orders.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=orders[0].keys())
    writer.writeheader()
    writer.writerows(orders)

print(f"orders.csv: {len(orders)} rows")
print("Done. Files written to data/raw/")
