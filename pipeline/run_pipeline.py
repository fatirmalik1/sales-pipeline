"""Entry point: run extract -> transform -> load for today's incoming files.

Usage (from the repo root):
    python pipeline/run_pipeline.py
"""
import sys

from extract import extract_orders
from transform import transform_orders
from load import load_orders


def main():
    orders = extract_orders()
    if not orders:
        print("No orders found in data/raw/incoming/. Nothing to do.")
        return 0
    transformed = transform_orders(orders)
    load_orders(transformed)
    print(f"Loaded {len(transformed)} order rows into data/analytics/daily_sales.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
