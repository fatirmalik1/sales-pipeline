#!/usr/bin/env python3
"""
Data-quality gate for the sales-pipeline demo.

Run this after pipeline/run_pipeline.py to verify today's load landed
cleanly:

    python checks/quality_checks.py

Exits 0 and prints "ALL CHECKS PASSED" only if every check below
passes; otherwise exits 1 and prints which checks failed and why.

Ground truth is derived independently of daily_sales.csv: it is the set
of distinct orders found across data/raw/incoming/ and data/raw/archive/
combined. That means these checks stay correct no matter how many times
the pipeline has run, whether files were archived yet, or which day it
is — they don't rely on a hardcoded "expected total."
"""
import csv
import glob
import os
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INCOMING_DIR = os.path.join(REPO_ROOT, "data", "raw", "incoming")
ARCHIVE_DIR = os.path.join(REPO_ROOT, "data", "raw", "archive")
CUSTOMERS_CSV = os.path.join(REPO_ROOT, "data", "customers.csv")
DAILY_SALES_CSV = os.path.join(REPO_ROOT, "data", "analytics", "daily_sales.csv")

REVENUE_TOLERANCE = 0.01


def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def load_ground_truth_orders():
    """Distinct orders across every raw order file, incoming or archived."""
    orders = {}
    paths = sorted(glob.glob(os.path.join(INCOMING_DIR, "*.csv"))) + \
        sorted(glob.glob(os.path.join(ARCHIVE_DIR, "*.csv")))
    for path in paths:
        for row in read_csv(path):
            orders[row["order_id"]] = row
    return orders


def main():
    checks = []

    ground_truth = load_ground_truth_orders()
    expected_row_count = len(ground_truth)
    expected_total = sum(float(r["amount"]) for r in ground_truth.values())

    daily_sales = read_csv(DAILY_SALES_CSV)
    customers = read_csv(CUSTOMERS_CSV)
    known_customer_ids = {c["customer_id"] for c in customers}

    actual_row_count = len(daily_sales)
    order_ids = [r["order_id"] for r in daily_sales]
    duplicate_ids = sorted({oid for oid in order_ids if order_ids.count(oid) > 1})
    null_customer_rows = [r["order_id"] for r in daily_sales if not r.get("customer_id")]
    unknown_customer_rows = [
        r["order_id"] for r in daily_sales
        if r.get("customer_id") and r["customer_id"] not in known_customer_ids
    ]
    actual_total = sum(float(r["amount"]) for r in daily_sales)
    remaining_incoming = sorted(glob.glob(os.path.join(INCOMING_DIR, "*.csv")))

    checks.append((
        "row_count_matches_expected",
        actual_row_count == expected_row_count,
        f"expected {expected_row_count} distinct orders in daily_sales.csv, found {actual_row_count}",
    ))
    checks.append((
        "no_duplicate_order_ids",
        len(duplicate_ids) == 0,
        f"duplicate order_ids in daily_sales.csv: {duplicate_ids}" if duplicate_ids else "no duplicates",
    ))
    checks.append((
        "no_null_customer_ids",
        len(null_customer_rows) == 0,
        f"rows with missing customer_id: {null_customer_rows}" if null_customer_rows else "none missing",
    ))
    checks.append((
        "customer_ids_exist",
        len(unknown_customer_rows) == 0,
        f"order_ids with unknown customer_id: {unknown_customer_rows}" if unknown_customer_rows else "all known",
    ))
    checks.append((
        "revenue_within_tolerance",
        abs(actual_total - expected_total) <= REVENUE_TOLERANCE,
        f"expected total ${expected_total:,.2f}, found ${actual_total:,.2f} "
        f"(diff ${actual_total - expected_total:,.2f})",
    ))
    checks.append((
        "incoming_archived_after_run",
        len(remaining_incoming) == 0,
        (f"files still sitting in data/raw/incoming/: "
         f"{[os.path.basename(p) for p in remaining_incoming]}") if remaining_incoming
        else "incoming/ is empty",
    ))

    passed = all(ok for _, ok, _ in checks)

    print("=== sales-pipeline data-quality checks ===")
    for name, ok, detail in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")

    if passed:
        print("\nALL CHECKS PASSED")
    else:
        print("\nCHECKS FAILED")

    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
