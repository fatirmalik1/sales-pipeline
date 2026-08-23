"""Transform step: join orders to their customer's segment."""
import csv
import os
from datetime import date

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUSTOMERS_CSV = os.path.join(REPO_ROOT, "data", "customers.csv")


def _load_customers():
    with open(CUSTOMERS_CSV, newline="") as f:
        return {row["customer_id"]: row for row in csv.DictReader(f)}


def transform_orders(orders, load_date=None):
    """Attach customer segment and a load_date to each order row."""
    customers = _load_customers()
    load_date = load_date or date.today().isoformat()
    transformed = []
    for order in orders:
        customer = customers.get(order["customer_id"], {})
        transformed.append({
            "order_id": order["order_id"],
            "customer_id": order["customer_id"],
            "segment": customer.get("segment", ""),
            "amount": order["amount"],
            "load_date": load_date,
        })
    return transformed
