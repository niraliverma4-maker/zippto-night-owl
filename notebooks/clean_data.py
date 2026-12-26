
from pathlib import Path
import pandas as pd

# ==========================================
# ZIPPTO NIGHT OWL - DATA CLEANING PIPELINE
# ==========================================

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUTPUT = DATA / "processed"

OUTPUT.mkdir(parents=True, exist_ok=True)

print("\n========== ZIPPTO DATA CLEANING ==========")

# 1. Read original data
orders = pd.read_csv(DATA / "orders.csv")

print("Raw order rows:", len(orders))

# 2. Convert timestamps into IST
def convert_to_ist(value):
    if pd.isna(value):
        return pd.NaT

    timestamp = pd.Timestamp(value)

    if timestamp.tzinfo is None:
        return timestamp.tz_localize("Asia/Kolkata")

    return timestamp.tz_convert("Asia/Kolkata")


orders["created_at_ist"] = orders["created_at"].apply(
    convert_to_ist
)

# 3. Standardize city names
city_mapping = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

orders["city"] = (
    orders["city"]
    .astype("string")
    .str.strip()
    .str.lower()
    .map(city_mapping)
)

if orders["city"].isna().any():
    raise ValueError("Unknown or missing city names found.")

# 4. Verify repeated order IDs
# Ignore source_system and raw timestamp because
# the two systems can represent the same instant differently.

comparison_columns = [
    column for column in orders.columns
    if column not in [
        "order_id",
        "source_system",
        "created_at",
        "created_at_ist"
    ]
]

conflicts = (
    orders.groupby("order_id")[comparison_columns]
    .nunique(dropna=False)
    .gt(1)
    .any(axis=1)
)

if conflicts.any():
    raise ValueError(
        f"Conflicting order IDs found: {conflicts.sum()}"
    )

# Verify timestamp consistency too
timestamp_conflicts = (
    orders.groupby("order_id")["created_at_ist"]
    .nunique(dropna=False)
    .gt(1)
)

if timestamp_conflicts.any():
    raise ValueError("Conflicting timestamps found.")

# 5. Count duplicate rows and duplicate order IDs
exact_duplicates_removed = int(
    orders.duplicated().sum()
)

duplicate_order_rows_removed = int(
    orders.duplicated("order_id").sum()
)

# Prefer app record when both sources represent the same order.
orders["source_priority"] = (
    orders["source_system"]
    .map({"app": 0, "legacy_pos": 1})
    .fillna(2)
)

orders = orders.sort_values(
    ["order_id", "source_priority"]
)

orders = orders.drop_duplicates(
    subset="order_id",
    keep="first"
)

orders = orders.drop(columns="source_priority")

print("Exact duplicate rows:", exact_duplicates_removed)
print("Duplicate order rows removed:", duplicate_order_rows_removed)

# 6. Exclude test orders
orders["is_test"] = (
    orders["is_test"]
    .astype("string")
    .str.lower()
    .map({"true": True, "false": False})
)

if orders["is_test"].isna().any():
    raise ValueError("Unexpected is_test values found.")

orders = orders[~orders["is_test"]].copy()

# 7. Separate delivered orders, refunds and cancellations
delivered = orders[
    orders["status"] == "DELIVERED"
].copy()

refunds = orders[
    orders["status"] == "REFUNDED"
].copy()

cancelled = orders[
    orders["status"] == "CANCELLED"
].copy()

# 8. Add night/day classification
def classify_period(timestamp):
    if pd.isna(timestamp):
        return pd.NA

    return "night" if timestamp.hour < 4 else "day"


for frame in [delivered, refunds]:
    frame["period"] = frame["created_at_ist"].apply(
        classify_period
    )

# 9. Identify launch-period orders
launch_date = pd.Timestamp(
    "2026-09-28 00:00:00",
    tz="Asia/Kolkata"
)

delivered["since_launch"] = (
    delivered["created_at_ist"] >= launch_date
)

refunds["since_launch"] = (
    refunds["created_at_ist"] >= launch_date
)

# 10. Save cleaned datasets
delivered.to_csv(
    OUTPUT / "delivered_orders.csv",
    index=False
)

refunds.to_csv(
    OUTPUT / "refunds_linked.csv",
    index=False
)

cancelled.to_csv(
    OUTPUT / "cancelled_orders.csv",
    index=False
)

# 11. Validation summary
print("\n========== CLEANING SUMMARY ==========")

print("Cleaned unique orders:", len(orders))
print("Delivered orders:", len(delivered))
print("Refund rows:", len(refunds))
print("Cancelled orders:", len(cancelled))

print("\nDelivered orders by city:")
print(delivered["city"].value_counts())

print("\nNight/day distribution:")
print(delivered["period"].value_counts())

print("\nOutput files saved in:", OUTPUT)

print("\n========== CLEANING COMPLETED ==========")
