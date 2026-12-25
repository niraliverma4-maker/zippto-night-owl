
from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

df = pd.read_csv(DATA_DIR / "orders.csv")

# Parse timestamps into IST.
# Z timestamps are UTC; timestamps without timezone are treated as IST.
def to_ist(value):
    if pd.isna(value):
        return pd.NaT

    timestamp = pd.Timestamp(value)

    if timestamp.tzinfo is None:
        timestamp = timestamp.tz_localize("Asia/Kolkata")
    else:
        timestamp = timestamp.tz_convert("Asia/Kolkata")

    return timestamp

df["created_at_ist"] = df["created_at"].apply(to_ist)

repeated = df[df.duplicated("order_id", keep=False)].copy()

print("\n========== ORDER ID AUDIT ==========")

print("\n1. Repeated IDs by source-system combination")

source_groups = (
    repeated.groupby("order_id")["source_system"]
    .agg(lambda x: "|".join(sorted(set(x))))
)

print(source_groups.value_counts())

print("\n2. Do repeated order IDs have matching IST timestamps?")

timestamp_match = (
    repeated.groupby("order_id")["created_at_ist"]
    .nunique(dropna=False)
)

print(timestamp_match.value_counts())

print("\n3. Do repeated order IDs have conflicting business values?")

check_columns = [
    "customer_id",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "is_test"
]

conflicts = (
    repeated.groupby("order_id")[check_columns]
    .nunique(dropna=False)
)

print("IDs with conflicting values:")
print((conflicts > 1).any(axis=1).sum())

print("\n4. Example records after IST conversion")

print(
    repeated[
        ["order_id", "source_system", "created_at",
         "created_at_ist", "status", "gmv"]
    ].head(20).to_string(index=False)
)

print("\n========== AUDIT COMPLETE ==========")
