
from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
orders = pd.read_csv(DATA_DIR / "orders.csv")

print("\n========== ORDER DATA PROFILE ==========")

print("\n1. ORDER STATUS COUNTS")
print(orders["status"].value_counts(dropna=False))

print("\n2. CITY VARIATIONS")
print(orders["city"].value_counts(dropna=False))

print("\n3. SOURCE SYSTEMS")
print(orders["source_system"].value_counts(dropna=False))

print("\n4. TIMESTAMP FORMAT COUNTS")

timestamps = orders["created_at"].astype("string").str.strip()

utc_z = timestamps.str.endswith("Z", na=False)
explicit_offset = timestamps.str.contains(
    r"[+-]\d{2}:\d{2}$", regex=True, na=False
)

print("Timestamps ending in Z:", int(utc_z.sum()))
print("Timestamps with explicit UTC offset:", int(explicit_offset.sum()))
print("Other timestamp formats:", int((~utc_z & ~explicit_offset).sum()))

print("\nUTC markers by source system:")
print(
    orders.assign(utc_z=utc_z)
    .groupby("source_system")["utc_z"]
    .agg(["count", "sum"])
)

print("\n5. DUPLICATE ANALYSIS")
print("Exact duplicate rows:", int(orders.duplicated().sum()))
print("Rows with duplicated order IDs:",
      int(orders["order_id"].duplicated(keep=False).sum()))
print("Number of duplicated order IDs:",
      int(orders.loc[
          orders["order_id"].duplicated(keep=False), "order_id"
      ].nunique()))

print("\n6. TEST ORDERS")
print(orders["is_test"].value_counts(dropna=False))

print("\n7. ORDER DATE SAMPLE")
print(orders["created_at"].head(10).to_string(index=False))

print("\n8. REFUND AND DELIVERY STATUS CHECK")
print(
    orders.groupby("status")
    [["gmv", "discount", "delivery_fee", "delivered_minutes"]]
    .agg(["count", "sum", "mean"])
    .to_string()
)

print("\n========== PROFILE COMPLETED ==========")
