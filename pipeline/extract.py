"""Extract step: read every order file waiting in data/raw/incoming/."""
import csv
import glob
import os

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INCOMING_DIR = os.path.join(REPO_ROOT, "data", "raw", "incoming")


def extract_orders():
    """Return a list of dict rows for every order sitting in incoming/."""
    orders = []
    for path in sorted(glob.glob(os.path.join(INCOMING_DIR, "*.csv"))):
        with open(path, newline="") as f:
            orders.extend(list(csv.DictReader(f)))
    return orders
