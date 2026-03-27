"""
generate_data.py
Generates a realistic synthetic Superstore-style sales dataset.
Run: python data/generate_data.py
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta
import random

random.seed(42)
np.random.seed(42)

# ── Configuration ────────────────────────────────────────────────────────────
NUM_RECORDS = 5000
START_DATE  = datetime(2021, 1, 1)
END_DATE    = datetime(2023, 12, 31)
OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "superstore_sales.csv")

# ── Reference Data ────────────────────────────────────────────────────────────
CATEGORIES = {
    "Technology":   ["Laptop", "Smartphone", "Tablet", "Monitor", "Keyboard", "Mouse", "Printer", "Webcam"],
    "Furniture":    ["Chair", "Desk", "Bookshelf", "Sofa", "Cabinet", "Table", "Lamp", "Wardrobe"],
    "Office Supplies": ["Pen Set", "Notebook", "Stapler", "Paper Ream", "Highlighters", "Binders", "Tape", "Scissors"],
}

REGIONS = ["West", "East", "South", "Central"]
STATES  = {
    "West":    ["California", "Washington", "Oregon", "Nevada", "Arizona"],
    "East":    ["New York", "Pennsylvania", "Florida", "New Jersey", "Massachusetts"],
    "South":   ["Texas", "Georgia", "North Carolina", "Virginia", "Tennessee"],
    "Central": ["Illinois", "Ohio", "Michigan", "Indiana", "Missouri"],
}

SEGMENTS   = ["Consumer", "Corporate", "Home Office"]
SHIP_MODES = ["Standard Class", "Second Class", "First Class", "Same Day"]

FIRST_NAMES = ["James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael",
               "Linda", "William", "Barbara", "David", "Susan", "Richard", "Jessica"]
LAST_NAMES  = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller",
               "Davis", "Wilson", "Anderson", "Taylor", "Thomas", "Moore", "Jackson"]


# ── Helpers ───────────────────────────────────────────────────────────────────
def random_date(start: datetime, end: datetime) -> datetime:
    delta = end - start
    return start + timedelta(days=random.randint(0, delta.days))


def generate_customer_pool(n: int = 500) -> list[dict]:
    customers = []
    for i in range(n):
        region = random.choice(REGIONS)
        state  = random.choice(STATES[region])
        name   = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        customers.append({
            "Customer ID":   f"CUST-{i+1:04d}",
            "Customer Name": name,
            "Segment":       random.choice(SEGMENTS),
            "Region":        region,
            "State":         state,
        })
    return customers


def build_record(order_id: str, customer: dict, order_date: datetime) -> dict:
    ship_days = {"Standard Class": 5, "Second Class": 3, "First Class": 2, "Same Day": 0}
    ship_mode = random.choice(SHIP_MODES)
    category  = random.choice(list(CATEGORIES.keys()))
    product   = random.choice(CATEGORIES[category])

    base_price   = round(np.random.uniform(10, 1500), 2)
    quantity     = random.randint(1, 10)
    discount     = round(random.choice([0, 0, 0, 0.05, 0.1, 0.15, 0.2, 0.3]), 2)
    sales        = round(base_price * quantity * (1 - discount), 2)
    profit_margin = np.random.uniform(0.05, 0.35) if discount < 0.2 else np.random.uniform(-0.1, 0.15)
    profit       = round(sales * profit_margin, 2)
    ship_date    = order_date + timedelta(days=ship_days[ship_mode] + random.randint(0, 2))

    return {
        "Order ID":      order_id,
        "Order Date":    order_date.strftime("%Y-%m-%d"),
        "Ship Date":     ship_date.strftime("%Y-%m-%d"),
        "Ship Mode":     ship_mode,
        "Customer ID":   customer["Customer ID"],
        "Customer Name": customer["Customer Name"],
        "Segment":       customer["Segment"],
        "Region":        customer["Region"],
        "State":         customer["State"],
        "Category":      category,
        "Sub-Category":  product,
        "Product Name":  f"{product} - Model {random.randint(100, 999)}",
        "Sales":         sales,
        "Quantity":      quantity,
        "Discount":      discount,
        "Profit":        profit,
    }


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    print("🔄  Generating synthetic sales data …")
    customers = generate_customer_pool(500)
    records   = []

    for i in range(NUM_RECORDS):
        order_id   = f"ORD-{i+1:05d}"
        customer   = random.choice(customers)
        order_date = random_date(START_DATE, END_DATE)
        records.append(build_record(order_id, customer, order_date))

    df = pd.DataFrame(records).sort_values("Order Date").reset_index(drop=True)
    df.to_csv(OUTPUT_PATH, index=False)

    print(f"✅  Dataset saved  → {OUTPUT_PATH}")
    print(f"    Rows    : {len(df):,}")
    print(f"    Columns : {df.shape[1]}")
    print(f"    Date range: {df['Order Date'].min()}  →  {df['Order Date'].max()}")


if __name__ == "__main__":
    main()
