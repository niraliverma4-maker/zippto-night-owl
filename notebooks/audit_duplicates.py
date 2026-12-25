
from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

df = pd.read_csv(DATA_DIR / "orders.csv")

print("\n========== DUPLICATE AUDIT ==========")

# Exact duplicate rows
exact = df[df.duplicated(keep=False)]

print("\n1. Exact duplicate rows, including originals:")
print(len(exact))

print("\nExact duplicate rows by status:")
print(exact["status"].value_counts())

# Repeated order IDs
repeated = df[df.duplicated("order_id", keep=False)]

print("\n2. Rows belonging to repeated order IDs:")
print(len(repeated))

print("\nNumber of repeated order IDs:")
print(repeated["order_id"].nunique())

print("\nRepeated order ID group sizes:")
print(
    df.groupby("order_id")
    .size()
    .value_counts()
    .sort_index()
    .to_string()
)

# Inspect examples
print("\n3. Example repeated order IDs:")

sample_ids = repeated["order_id"].drop_duplicates().head(10)

columns = [
    "order_id",
    "customer_id",
    "created_at",
    "source_system",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "is_test"
]

print(
    df[df["order_id"].isin(sample_ids)][columns]
    .sort_values("order_id")
    .to_string(index=False)
)

print("\n4. Delivered exact duplicate rows:")
delivered = df[df["status"].eq("DELIVERED")]

print(
    "Exact duplicates among delivered rows:",
    delivered.duplicated().sum()
)

print("\n========== AUDIT COMPLETED ==========")
