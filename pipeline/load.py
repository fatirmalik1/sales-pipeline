"""Load step: append transformed orders to the analytics table, then
write a run entry to monitoring/run_log.jsonl.

NOTE: the monitoring entry below reports SUCCESS as soon as the append
finishes. It does not check the data it just wrote against anything —
that verification is a separate step (see checks/quality_checks.py),
and at present nothing wires the two together.
"""
import csv
import json
import os
from datetime import datetime, timezone

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DAILY_SALES_CSV = os.path.join(REPO_ROOT, "data", "analytics", "daily_sales.csv")
RUN_LOG = os.path.join(REPO_ROOT, "monitoring", "run_log.jsonl")

FIELDNAMES = ["order_id", "customer_id", "segment", "amount", "load_date"]


def load_orders(transformed_orders):
    file_exists = os.path.exists(DAILY_SALES_CSV) and os.path.getsize(DAILY_SALES_CSV) > 0
    with open(DAILY_SALES_CSV, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        if not file_exists:
            writer.writeheader()
        for row in transformed_orders:
            writer.writerow(row)

    _log_run(rows_loaded=len(transformed_orders))


def _log_run(rows_loaded):
    with open(DAILY_SALES_CSV, newline="") as f:
        total_revenue = sum(float(r["amount"]) for r in csv.DictReader(f))

    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "status": "SUCCESS",
        "rows_loaded_this_run": rows_loaded,
        "total_revenue_in_daily_sales": round(total_revenue, 2),
    }
    os.makedirs(os.path.dirname(RUN_LOG), exist_ok=True)
    with open(RUN_LOG, "a") as f:
        f.write(json.dumps(entry) + "\n")
