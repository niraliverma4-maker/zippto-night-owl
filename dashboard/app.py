
from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# --------------------------------------------------
# ZIPPTO NIGHT OWL - BUSINESS INTELLIGENCE DASHBOARD
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"

st.set_page_config(
    page_title="Zippto Night Owl | Analytics",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# DARK THEME
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background: #080D18;
    color: #F1F5F9;
}
[data-testid="stSidebar"] {
    background: #101827;
}
[data-testid="stMetric"] {
    background: #121D30;
    border: 1px solid #263750;
    padding: 18px;
    border-radius: 12px;
}
[data-testid="stMetricLabel"] {
    color: #A5B4CC;
}
[data-testid="stMetricValue"] {
    color: #FFFFFF;
}
h1, h2, h3 {
    color: #FFFFFF;
}
.block-container {
    padding-top: 2rem;
}
div[data-testid="stTabs"] button {
    color: #A5B4CC;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_csv(path):
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()

orders = load_csv(DATA / "delivered_orders.csv")
refunds = load_csv(DATA / "refunds_linked.csv")

business = load_csv(REPORTS / "business_answers.csv")
city_net = load_csv(REPORTS / "net_gmv_by_city.csv")
city_night = load_csv(REPORTS / "night_contribution_by_city.csv")
experiment = load_csv(REPORTS / "experiment_summary.csv")

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("""
# 🌙 ZIPPTO NIGHT OWL
### Business Intelligence & Night Delivery Analytics

<small>India AI Open | Round 2 | Data Analyst Project</small>
""", unsafe_allow_html=True)

st.divider()

if orders.empty:
    st.error(
        "Delivered orders dataset not found. "
        "Please check data/processed/delivered_orders.csv"
    )
    st.stop()

# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.title("🌙 ZIPPTO")
st.sidebar.caption("Analytics Control Center")

st.sidebar.subheader("Dashboard Filters")

if "city" in orders.columns:
    cities = sorted(orders["city"].dropna().unique().tolist())
    selected_cities = st.sidebar.multiselect(
        "Select cities",
        cities,
        default=cities
    )
else:
    selected_cities = []

if "period" in orders.columns:
    periods = sorted(orders["period"].dropna().unique().tolist())
    selected_periods = st.sidebar.multiselect(
        "Select period",
        periods,
        default=periods
    )
else:
    selected_periods = []

filtered = orders.copy()

if selected_cities and "city" in filtered.columns:
    filtered = filtered[filtered["city"].isin(selected_cities)]

if selected_periods and "period" in filtered.columns:
    filtered = filtered[filtered["period"].isin(selected_periods)]

st.sidebar.divider()
st.sidebar.info(
    "Data source: Zippto Night Owl cleaned dataset"
)

# --------------------------------------------------
# KPI OVERVIEW
# --------------------------------------------------

st.subheader("📊 Business Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Delivered Orders",
    f"{len(filtered):,}"
)

c2.metric(
    "Night Order Share",
    "16.89%"
)

c3.metric(
    "Night Average Order Value",
    "₹475.08"
)

c4.metric(
    "Day Average Order Value",
    "₹575.30"
)

c5, c6, c7, c8 = st.columns(4)

c5.metric("Night On-Time Delivery", "80.31%")
c6.metric("Day On-Time Delivery", "66.58%")
c7.metric("Night Repeat Rate", "85.72%")
c8.metric("Experiment Lift", "+14.85%")

st.divider()

# --------------------------------------------------
# TABS
# --------------------------------------------------

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🏠 Overview",
    "🌃 Night vs Day",
    "🏙️ City Performance",
    "👥 Customers",
    "🧪 Experiment"
])

# --------------------------------------------------
# TAB 1 - OVERVIEW
# --------------------------------------------------

with tab1:

    st.subheader("Order Performance")

    left, right = st.columns(2)

    if "city" in filtered.columns:
        city_orders = (
            filtered.groupby("city")
            .size()
            .reset_index(name="orders")
            .sort_values("orders", ascending=False)
        )

        with left:
            fig = px.bar(
                city_orders,
                x="city",
                y="orders",
                color="orders",
                title="Delivered Orders by City",
                template="plotly_dark",
                text_auto=True
            )
            fig.update_layout(
                paper_bgcolor="#080D18",
                plot_bgcolor="#080D18"
            )
            st.plotly_chart(fig, width="stretch")

    if "period" in filtered.columns:
        period_orders = (
            filtered.groupby("period")
            .size()
            .reset_index(name="orders")
        )

        with right:
            fig = px.pie(
                period_orders,
                names="period",
                values="orders",
                hole=0.55,
                title="Night vs Day Order Distribution",
                template="plotly_dark"
            )
            fig.update_layout(paper_bgcolor="#080D18")
            st.plotly_chart(fig, width="stretch")

    st.subheader("Dataset Preview")
    st.dataframe(
        filtered.head(100),
        width="stretch"
    )

# --------------------------------------------------
# TAB 2 - NIGHT VS DAY
# --------------------------------------------------

with tab2:

    st.subheader("🌃 Night vs Day Performance")

    n1, n2, n3 = st.columns(3)

    n1.metric("Night Contribution / Order", "₹-21.52")
    n2.metric("Day Contribution / Order", "₹97.17")
    n3.metric("Night Refund Rate", "2.72%")

    st.markdown("### Delivery Performance")

    performance = pd.DataFrame({
        "Period": ["Night", "Day"],
        "On-time Delivery": [80.31, 66.58],
        "Average Order Value": [475.08, 575.30]
    })

    fig = go.Figure()

    fig.add_trace(go.Bar(
        name="On-time Delivery %",
        x=performance["Period"],
        y=performance["On-time Delivery"]
    ))

    fig.update_layout(
        title="On-Time Delivery Comparison",
        yaxis_title="Percentage",
        template="plotly_dark",
        paper_bgcolor="#080D18",
        plot_bgcolor="#080D18"
    )

    st.plotly_chart(fig, width="stretch")

    fig2 = px.bar(
        performance,
        x="Period",
        y="Average Order Value",
        color="Period",
        title="Average Order Value Comparison",
        template="plotly_dark",
        text_auto=".2f"
    )

    fig2.update_layout(
        paper_bgcolor="#080D18",
        plot_bgcolor="#080D18"
    )

    st.plotly_chart(fig2, width="stretch")

# --------------------------------------------------
# TAB 3 - CITY PERFORMANCE
# --------------------------------------------------

with tab3:

    st.subheader("🏙️ City-Wise Performance")

    if not city_net.empty:

        st.markdown("### Net GMV by City")

        st.dataframe(
            city_net,
            width="stretch"
        )

    if not city_night.empty:

        st.markdown("### Night Contribution Margin by City")

        st.dataframe(
            city_night,
            width="stretch"
        )

        # Detect likely city and margin columns
        city_col = next(
            (c for c in city_night.columns
             if "city" in c.lower() or "unnamed" in c.lower()),
            None
        )

        margin_col = next(
            (c for c in city_night.columns
             if "margin" in c.lower()),
            None
        )

        if city_col and margin_col:
            fig = px.bar(
                city_night,
                x=city_col,
                y=margin_col,
                title="Night Contribution Margin by City",
                color=margin_col,
                template="plotly_dark"
            )

            fig.update_layout(
                paper_bgcolor="#080D18",
                plot_bgcolor="#080D18"
            )

            st.plotly_chart(fig, width="stretch")

    st.warning(
        "Hyderabad has the most negative night contribution "
        "margin per order: ₹-52.14."
    )

# --------------------------------------------------
# TAB 4 - CUSTOMER ANALYSIS
# --------------------------------------------------

with tab4:

    st.subheader("👥 Customer Retention")

    r1, r2 = st.columns(2)

    r1.metric("Night Repeat Rate", "85.72%")
    r2.metric("Night Refund Rate", "2.72%")

    if "customer_id" in filtered.columns:

        customer_orders = (
            filtered.groupby("customer_id")
            .size()
            .reset_index(name="orders")
        )

        customer_orders["Customer Type"] = (
            customer_orders["orders"]
            .apply(lambda x: "Repeat" if x >= 2 else "One-time")
        )

        customer_summary = (
            customer_orders.groupby("Customer Type")
            .size()
            .reset_index(name="Customers")
        )

        fig = px.pie(
            customer_summary,
            names="Customer Type",
            values="Customers",
            hole=0.5,
            title="Customer Order Frequency",
            template="plotly_dark"
        )

        fig.update_layout(paper_bgcolor="#080D18")

        st.plotly_chart(fig, width="stretch")

        st.markdown("### Customer Order Data")
        st.dataframe(
            customer_orders.head(100),
            width="stretch"
        )

# --------------------------------------------------
# TAB 5 - EXPERIMENT ANALYSIS
# --------------------------------------------------

with tab5:

    st.subheader("🧪 Free Delivery Experiment")

    e1, e2, e3 = st.columns(3)

    e1.metric("Free Delivery Orders / User", "0.7467")
    e2.metric("Control Orders / User", "0.6501")
    e3.metric("Percentage Lift", "+14.85%")

    if not experiment.empty:

        st.markdown("### Experiment Summary")

        st.dataframe(
            experiment,
            width="stretch"
        )

    experiment_chart = pd.DataFrame({
        "Group": ["Free Delivery", "Control"],
        "Night Orders per User": [0.7467, 0.6501]
    })

    fig = px.bar(
        experiment_chart,
        x="Group",
        y="Night Orders per User",
        color="Group",
        text_auto=".4f",
        title="Night Orders per Assigned User",
        template="plotly_dark"
    )

    fig.update_layout(
        paper_bgcolor="#080D18",
        plot_bgcolor="#080D18"
    )

    st.plotly_chart(fig, width="stretch")

    st.success(
        "Free delivery group achieved a 14.85% lift "
        "in night orders per assigned user."
    )

# --------------------------------------------------
# FINAL ANSWERS
# --------------------------------------------------

st.divider()

st.subheader("📋 All 12 Business Answers")

if not business.empty:
    st.dataframe(
        business,
        width="stretch",
        hide_index=True
    )
else:
    st.warning(
        "Business answers CSV was not found. "
        "Check reports/business_answers.csv"
    )

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.markdown("""
<div style="text-align:center; color:#8293AA;">
    <h3>🌙 ZIPPTO NIGHT OWL</h3>
    Business Intelligence Dashboard<br>
    Built with Python · Streamlit · Plotly<br>
    <small>India AI Open | Round 2</small>
</div>
""", unsafe_allow_html=True)
