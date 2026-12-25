
from pathlib import Path
import pandas as pd

# ==========================================
# ZIPPTO NIGHT OWL - REFUND LINKING
# ==========================================

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "processed"

print("\n========== REFUND LINKING ==========")

# 1. Read cleaned datasets
delivered = pd.read_csv(DATA / "delivered_orders.csv")
refunds = pd.read_csv(DATA / "refunds.csv")

print("Delivered orders:", len(delivered))
print("Total refund rows:", len(refunds))

# 2. Create original order reference
# Example: O00000236-R becomes O00000236

refunds["linked_order_id"] = (
    refunds["order_id"]
    .astype(str)
    .str.replace(r"-R$", "", regex=True)
)

# 3. Prepare original order information
order_details = delivered[
    [
        "order_id",
        "city",
        "created_at_ist",
        "period",
        "since_launch"
    ]
].copy()

order_details = order_details.rename(
    columns={
        "order_id": "linked_order_id"
    }
)

# 4. Remove existing metadata from refund rows
# Original order metadata will be used instead.

refunds = refunds.drop(
    columns=[
        "city",
        "created_at_ist",
        "period",
        "since_launch"
    ],
    errors="ignore"
)

# 5. Link refunds with original delivered orders

linked = refunds.merge(
    order_details,
    on="linked_order_id",
    how="left",
    validate="many_to_one",
    indicator=True
)

# 6. Validate refund matching

matched = int(
    (linked["_merge"] == "both").sum()
)

unmatched = int(
    (linked["_merge"] == "left_only").sum()
)

print("\n========== MATCHING RESULTS ==========")
print("Total refunds:", len(linked))
print("Matched refunds:", matched)
print("Unmatched refunds:", unmatched)

if unmatched > 0:
    print("\nUnmatched refund examples:")
    print(
        linked.loc[
            linked["_merge"] == "left_only",
            ["order_id", "linked_order_id"]
        ].head(10)
    )

    raise ValueError(
        "Some refunds could not be linked. "
        "Check the original order references."
    )

# 7. Remove temporary merge indicator
linked = linked.drop(columns=["_merge"])

# 8. Verify linked data
print("\n========== REFUND SUMMARY ==========")

print("\nRefund amount by city:")
print(
    linked.groupby("city")["gmv"]
    .sum()
    .sort_values()
)

print("\nRefund amount by period:")
print(
    linked.groupby("period")["gmv"]
    .sum()
)

print("\nRefund amount by launch period:")
print(
    linked.groupby("since_launch")["gmv"]
    .sum()
)

# 9. Save corrected refund dataset

output_file = DATA / "refunds_linked.csv"

linked.to_csv(
    output_file,
    index=False
)

# 10. Final validation

print("\n========== FINAL VALIDATION ==========")

print("Refund rows saved:", len(linked))
print(
    "Unique refund IDs:",
    linked["order_id"].nunique()
)

print(
    "Unique linked order IDs:",
    linked["linked_order_id"].nunique()
)

print(
    "Total refunded GMV:",
    round(linked["gmv"].sum(), 2)
)

print("Output file:", output_file)

print("\n========== LINKING COMPLETED ==========")
