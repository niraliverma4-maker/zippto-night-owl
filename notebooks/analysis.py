
from pathlib import Path
import pandas as pd
import json

# ==========================================================
# ZIPPTO NIGHT OWL - COMPLETE BUSINESS ANALYSIS
# ==========================================================

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
PROCESSED = DATA / "processed"
REPORTS = ROOT / "reports"

REPORTS.mkdir(exist_ok=True)

TZ = "Asia/Kolkata"
LAUNCH = pd.Timestamp("2026-09-28 00:00:00", tz=TZ)


# ==========================================================
# 1. HELPER FUNCTIONS
# ==========================================================

def read_csv(path):
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    return pd.read_csv(path, low_memory=False)


def parse_timestamp(value):
    if pd.isna(value) or str(value).strip() == "":
        return pd.NaT

    try:
        ts = pd.Timestamp(value)

        if ts.tzinfo is None:
            return ts.tz_localize(TZ)

        return ts.tz_convert(TZ)

    except (ValueError, TypeError, OverflowError):
        return pd.NaT


def parse_ist(series):
    return pd.to_datetime(
        series.map(parse_timestamp),
        errors="coerce"
    )


def clean_city(series):
    mapping = {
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

    return (
        series.astype(str)
        .str.strip()
        .str.lower()
        .map(mapping)
        .fillna(series.astype(str).str.strip())
    )


def money(value):
    return f"Rs. {value:,.2f}"


def check_columns(df, required, filename):
    missing = [c for c in required if c not in df.columns]

    if missing:
        raise ValueError(
            f"{filename} missing columns: {missing}\n"
            f"Available: {df.columns.tolist()}"
        )


# ==========================================================
# 2. LOAD DATA
# ==========================================================

print("\n" + "=" * 65)
print("       ZIPPTO NIGHT OWL - BUSINESS ANALYSIS")
print("=" * 65)

raw = read_csv(DATA / "orders.csv")

delivered = read_csv(
    PROCESSED / "delivered_orders.csv"
)

refunds = read_csv(
    PROCESSED / "refunds_linked.csv"
)

stores = read_csv(DATA / "stores.csv")

assignments = read_csv(
    DATA / "experiment_assignment.csv"
)

rider_costs = read_csv(
    DATA / "cost_rider_by_hour.csv"
)

with open(DATA / "cost_sheet.json", "r") as f:
    costs = json.load(f)


# ==========================================================
# 3. VALIDATE DATA
# ==========================================================

check_columns(
    raw,
    ["order_id", "created_at", "source_system"],
    "orders.csv"
)

check_columns(
    delivered,
    [
        "order_id", "customer_id", "store_id",
        "city", "created_at", "gmv", "discount",
        "delivery_fee", "promised_minutes",
        "delivered_minutes"
    ],
    "delivered_orders.csv"
)

check_columns(
    stores,
    ["store_id", "city", "night_enabled"],
    "stores.csv"
)

check_columns(
    assignments,
    ["customer_id", "experiment_group"],
    "experiment_assignment.csv"
)

check_columns(
    rider_costs,
    ["hour", "rider_cost_per_order"],
    "cost_rider_by_hour.csv"
)


# ==========================================================
# 4. RAW DATA AUDIT
# ==========================================================

raw_rows = len(raw)

exact_duplicates = int(raw.duplicated().sum())

duplicate_order_rows = int(
    raw.duplicated(
        subset=["order_id"],
        keep="first"
    ).sum()
)

timestamp_text = raw["created_at"].astype(str).str.strip()

utc_z = timestamp_text.str.endswith("Z")

utc_offset = timestamp_text.str.contains(
    r"[+-]00:00$",
    regex=True,
    na=False
)

utc_rows = int((utc_z | utc_offset).sum())

invalid_raw_timestamps = int(
    parse_ist(raw["created_at"]).isna().sum()
)


# ==========================================================
# 5. CLEAN DELIVERED DATA
# ==========================================================

d = delivered.copy()

d["city"] = clean_city(d["city"])

d["created_at_ist"] = parse_ist(d["created_at"])

d = d.dropna(
    subset=["created_at_ist"]
).copy()

numeric_columns = [
    "gmv",
    "discount",
    "delivery_fee",
    "promised_minutes",
    "delivered_minutes"
]

for col in numeric_columns:
    d[col] = pd.to_numeric(
        d[col],
        errors="coerce"
    )

if "status" in d.columns:
    d = d[
        d["status"].astype(str).str.upper() == "DELIVERED"
    ].copy()

# One delivered record per order ID
d = d.drop_duplicates(
    subset=["order_id"],
    keep="first"
).copy()

d["hour"] = d["created_at_ist"].dt.hour

d["period"] = d["hour"].apply(
    lambda h: "night" if 0 <= h < 4 else "day"
)

d["since_launch"] = (
    d["created_at_ist"] >= LAUNCH
)


# ==========================================================
# 6. LINK REFUNDS TO ORIGINAL ORDERS
# ==========================================================

r = refunds.copy()

if "linked_order_id" in r.columns:

    r["original_order_id"] = (
        r["linked_order_id"].astype(str).str.strip()
    )

elif "order_id" in r.columns:

    r["original_order_id"] = (
        r["order_id"]
        .astype(str)
        .str.replace(r"-R$", "", regex=True)
    )

else:
    raise ValueError(
        "Refund file has no linked_order_id or order_id."
    )

r["gmv"] = pd.to_numeric(
    r["gmv"],
    errors="coerce"
).fillna(0)

lookup = d[
    [
        "order_id",
        "city",
        "period",
        "since_launch"
    ]
].drop_duplicates("order_id")

lookup = lookup.rename(
    columns={
        "order_id": "original_order_id",
        "city": "original_city",
        "period": "original_period",
        "since_launch": "original_since_launch"
    }
)

r = r.merge(
    lookup,
    on="original_order_id",
    how="left"
)

r = r.dropna(
    subset=["original_city"]
).copy()


# ==========================================================
# 7. COST CALCULATIONS
# ==========================================================

gross_margin = float(
    costs["gross_margin_on_goods"]
)

packaging_cost = float(
    costs["packaging_cost_per_order"]
)

night_store_cost = float(
    costs["night_store_cost_per_store_per_night_inr"]
)

rider_costs["hour"] = pd.to_numeric(
    rider_costs["hour"]
)

rider_costs["rider_cost_per_order"] = pd.to_numeric(
    rider_costs["rider_cost_per_order"]
)

rider_map = rider_costs.set_index(
    "hour"
)["rider_cost_per_order"].to_dict()

d["rider_cost"] = d["hour"].map(rider_map)

if d["rider_cost"].isna().any():
    raise ValueError("Rider cost missing for one or more hours.")

# Net revenue
d["net_revenue"] = (
    gross_margin * (d["gmv"] - d["discount"])
    + d["delivery_fee"]
)

# Contribution before fixed night store cost
d["variable_cm"] = (
    d["net_revenue"]
    - d["rider_cost"]
    - packaging_cost
)


# ==========================================================
# 8. SINCE LAUNCH FILTER
# ==========================================================

since = d[
    d["since_launch"]
].copy()

night = since[
    since["period"] == "night"
].copy()

day = since[
    since["period"] == "day"
].copy()

if since.empty:
    raise ValueError("No delivered orders found since launch.")

last_date = d["created_at_ist"].max().date()

calendar_nights = max(
    0,
    (last_date - LAUNCH.date()).days + 1
)

stores["city"] = clean_city(stores["city"])

stores["night_enabled"] = (
    stores["night_enabled"]
    .astype(str)
    .str.strip()
    .str.lower()
    .isin(["true", "1", "yes"])
)

enabled_stores = int(
    stores["night_enabled"].sum()
)

total_night_store_cost = (
    enabled_stores
    * calendar_nights
    * night_store_cost
)


# ==========================================================
# QUESTION 1 - DELIVERED ORDERS
# ==========================================================

q1 = len(d)


# ==========================================================
# QUESTION 2 - NET GMV BY CITY
# ==========================================================

delivered_city = (
    since.groupby("city")["gmv"]
    .sum()
    .rename("delivered_gmv")
)

refunds_launch = r[
    r["original_since_launch"] == True
].copy()

refund_city = (
    refunds_launch.groupby("original_city")["gmv"]
    .sum()
    .rename("refund_gmv")
)

city_net = pd.concat(
    [delivered_city, refund_city],
    axis=1
).fillna(0)

city_net["net_gmv"] = (
    city_net["delivered_gmv"]
    + city_net["refund_gmv"]
)

city_net = city_net.sort_values(
    "net_gmv",
    ascending=False
)


# ==========================================================
# QUESTION 3 - NIGHT ORDER SHARE
# ==========================================================

night_share = (
    len(night) / len(since) * 100
)


# ==========================================================
# QUESTION 4 - AVERAGE ORDER VALUE
# ==========================================================

night_aov = night["gmv"].mean()

day_aov = day["gmv"].mean()


# ==========================================================
# QUESTION 5 - ON-TIME DELIVERY
# ==========================================================

night_ontime = (
    night["delivered_minutes"]
    .le(night["promised_minutes"])
    .mean() * 100
)

day_ontime = (
    day["delivered_minutes"]
    .le(day["promised_minutes"])
    .mean() * 100
)


# ==========================================================
# QUESTION 6 - CONTRIBUTION MARGIN
# ==========================================================

night_total_cm = (
    night["variable_cm"].sum()
    - total_night_store_cost
)

day_total_cm = day["variable_cm"].sum()

night_cm_order = (
    night_total_cm / len(night)
)

day_cm_order = (
    day_total_cm / len(day)
)


# ==========================================================
# QUESTION 7 - CITY NIGHT PROFITABILITY
# ==========================================================

enabled_by_city = (
    stores.groupby("city")["night_enabled"]
    .sum()
)

city_night = night.groupby("city").agg(
    night_orders=("order_id", "count"),
    variable_cm=("variable_cm", "sum")
)

city_night["enabled_stores"] = (
    city_night.index.map(enabled_by_city)
    .fillna(0)
)

city_night["store_night_cost"] = (
    city_night["enabled_stores"]
    * calendar_nights
    * night_store_cost
)

city_night["total_cm"] = (
    city_night["variable_cm"]
    - city_night["store_night_cost"]
)

city_night["cm_per_night_order"] = (
    city_night["total_cm"]
    / city_night["night_orders"]
)

city_night = city_night.sort_values(
    "cm_per_night_order"
)


# ==========================================================
# QUESTION 8 - NIGHT REPEAT RATE
# ==========================================================

night_counts = (
    night.groupby("customer_id")["order_id"]
    .nunique()
)

night_customers = len(night_counts)

repeat_customers = int(
    (night_counts >= 2).sum()
)

night_repeat_rate = (
    repeat_customers / night_customers * 100
    if night_customers else 0
)


# ==========================================================
# QUESTION 9 - REFUND RATE
# ==========================================================

night_refund = abs(
    refunds_launch.loc[
        refunds_launch["original_period"] == "night",
        "gmv"
    ].sum()
)

day_refund = abs(
    refunds_launch.loc[
        refunds_launch["original_period"] == "day",
        "gmv"
    ].sum()
)

night_refund_rate = (
    night_refund / night["gmv"].sum() * 100
    if night["gmv"].sum() else 0
)

day_refund_rate = (
    day_refund / day["gmv"].sum() * 100
    if day["gmv"].sum() else 0
)


# ==========================================================
# QUESTION 10 - DUPLICATE ORDER ROWS
# ==========================================================

q10 = duplicate_order_rows


# ==========================================================
# QUESTION 11 - UTC TIMESTAMPS
# ==========================================================

q11 = utc_rows


# ==========================================================
# QUESTION 12 - EXPERIMENT ANALYSIS
# ==========================================================

assignments["experiment_group"] = (
    assignments["experiment_group"]
    .astype(str)
    .str.strip()
    .str.lower()
)

assignments = assignments.drop_duplicates(
    subset=["customer_id"]
)

customer_night = (
    night.groupby("customer_id")["order_id"]
    .nunique()
    .rename("night_orders")
)

experiment = assignments[
    ["customer_id", "experiment_group"]
].merge(
    customer_night,
    left_on="customer_id",
    right_index=True,
    how="left"
)

experiment["night_orders"] = (
    experiment["night_orders"].fillna(0)
)

experiment_summary = experiment.groupby(
    "experiment_group"
).agg(
    assigned_users=("customer_id", "nunique"),
    night_orders=("night_orders", "sum")
)

experiment_summary[
    "night_orders_per_assigned_user"
] = (
    experiment_summary["night_orders"]
    / experiment_summary["assigned_users"]
)

if not {"free_delivery", "control"}.issubset(
    experiment_summary.index
):
    raise ValueError("Both experiment groups are required.")

free_rate = experiment_summary.loc[
    "free_delivery",
    "night_orders_per_assigned_user"
]

control_rate = experiment_summary.loc[
    "control",
    "night_orders_per_assigned_user"
]

lift = (
    (free_rate / control_rate - 1) * 100
    if control_rate else float("nan")
)


# ==========================================================
# FINAL ANSWER TABLE
# ==========================================================

answers = [
    [
        1,
        f"{q1:,}",
        "Count cleaned delivered orders."
    ],
    [
        2,
        "See city ranking below",
        "SUM(delivered GMV) + SUM(linked refund GMV) by city."
    ],
    [
        3,
        f"{night_share:.2f}%",
        "Night orders / all delivered orders since launch * 100."
    ],
    [
        4,
        f"Night {money(night_aov)}; Day {money(day_aov)}",
        "AVG(GMV) by night and day."
    ],
    [
        5,
        f"Night {night_ontime:.2f}%; Day {day_ontime:.2f}%",
        "Delivered within promised minutes / orders * 100."
    ],
    [
        6,
        f"Night {money(night_cm_order)}; Day {money(day_cm_order)}",
        "Net revenue minus rider, packaging and night store costs."
    ],
    [
        7,
        (
            f"{city_night.index[0]} "
            f"({money(city_night.iloc[0]['cm_per_night_order'])})"
        ),
        "City-wise night contribution margin per order."
    ],
    [
        8,
        f"{night_repeat_rate:.2f}%",
        "Repeat night customers / all night customers * 100."
    ],
    [
        9,
        f"Night {night_refund_rate:.2f}%; Day {day_refund_rate:.2f}%",
        "Refunded GMV / delivered GMV by period * 100."
    ],
    [
        10,
        f"{q10:,}",
        "Repeated order ID rows after the first occurrence."
    ],
    [
        11,
        f"{q11:,}",
        "Raw timestamps ending in Z or explicit UTC +00:00."
    ],
    [
        12,
        (
            f"Free: {free_rate:.4f}; "
            f"Control: {control_rate:.4f}; "
            f"Lift: {lift:.2f}%"
        ),
        "Night orders per assigned user and percentage lift."
    ]
]

answer_df = pd.DataFrame(
    answers,
    columns=[
        "Question",
        "Answer",
        "Query / Calculation"
    ]
)


# ==========================================================
# PRINT RESULTS
# ==========================================================

print("\n" + "=" * 65)
print("RAW DATA AUDIT")
print("=" * 65)

print(f"Raw order rows: {len(raw):,}")
print(f"Exact duplicate rows: {exact_duplicates:,}")
print(f"Duplicate order rows removed: {q10:,}")
print(f"Raw UTC timestamp rows: {q11:,}")
print(f"Invalid raw timestamps: {invalid_raw_timestamps:,}")
print(f"Clean delivered orders: {q1:,}")
print(f"Calendar nights since launch: {calendar_nights}")
print(f"Night-enabled stores: {enabled_stores}")
print(f"All-store night cost: {money(total_night_store_cost)}")


print("\n" + "=" * 65)
print("Q2 - NET GMV BY CITY")
print("=" * 65)

print(city_net.to_string(
    float_format=lambda x: f"{x:,.2f}"
))


print("\n" + "=" * 65)
print("Q6 - CONTRIBUTION MARGIN")
print("=" * 65)

print(f"Night orders: {len(night):,}")
print(f"Night store cost: {money(total_night_store_cost)}")
print(f"Night CM/order: {money(night_cm_order)}")
print(f"Day CM/order: {money(day_cm_order)}")


print("\n" + "=" * 65)
print("Q7 - NIGHT CONTRIBUTION BY CITY")
print("=" * 65)

print(city_night.to_string(
    float_format=lambda x: f"{x:,.2f}"
))


print("\n" + "=" * 65)
print("Q12 - EXPERIMENT RESULTS")
print("=" * 65)

print(experiment_summary.to_string(
    float_format=lambda x: f"{x:,.4f}"
))

print(f"Percentage lift: {lift:.2f}%")


print("\n" + "=" * 65)
print("FINAL ANSWER TABLE")
print("=" * 65)

print(answer_df.to_string(index=False))


# ==========================================================
# SAVE REPORTS
# ==========================================================

answer_df.to_csv(
    REPORTS / "business_answers.csv",
    index=False
)

city_net.to_csv(
    REPORTS / "net_gmv_by_city.csv"
)

city_night.to_csv(
    REPORTS / "night_contribution_by_city.csv"
)

experiment_summary.to_csv(
    REPORTS / "experiment_summary.csv"
)


print("\n" + "=" * 65)
print("ANALYSIS COMPLETED SUCCESSFULLY")
print("=" * 65)

print("Reports saved in:", REPORTS)
