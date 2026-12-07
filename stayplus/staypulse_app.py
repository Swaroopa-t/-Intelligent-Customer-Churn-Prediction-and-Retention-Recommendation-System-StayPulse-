import streamlit as st
import pandas as pd


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="StayPulse - Customer Churn Intelligence",
    page_icon="📡",
    layout="wide"
)


# ============================================================
# LOAD DATA
# ============================================================

DATA_PATH = "results/staypulse_customers.csv"

@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH)


df = load_data()


# ============================================================
# RETENTION RECOMMENDATION ENGINE
# ============================================================

def get_recommendation(row):

    recommendations = []

    # Network problems
    if row["avg_call_drop_rate_pct"] >= 5:
        recommendations.append(
            "📡 Investigate network/call-drop issues"
        )

    if row["avg_data_speed_mbps"] < 20:
        recommendations.append(
            "🚀 Offer network/speed improvement or upgrade"
        )

    if row["network_generation"] == "3G":
        recommendations.append(
            "📶 Encourage migration to 4G/5G"
        )

    # Customer complaints/support
    if row["num_complaints_6mo"] >= 3:
        recommendations.append(
            "🎧 Priority customer-support follow-up"
        )

    if row["num_support_calls_6mo"] >= 5:
        recommendations.append(
            "☎️ Assign dedicated support follow-up"
        )

    # Billing
    if row["data_overage_charges_eur"] >= 10:
        recommendations.append(
            "💰 Offer a higher-data plan to reduce overage charges"
        )

    if row["num_late_payments_6mo"] >= 2:
        recommendations.append(
            "💳 Offer payment assistance or easier payment options"
        )

    # Contract
    if row["contract_duration"] == "monthly":
        recommendations.append(
            "📄 Offer a discounted longer-term contract"
        )

    # Plan
    if row["plan_tier"] == "basic":
        recommendations.append(
            "⬆️ Offer a personalized plan upgrade"
        )

    # High churn risk
    if row["churn_probability"] >= 0.65:
        recommendations.append(
            "🚨 Immediate retention outreach"
        )
    elif row["churn_probability"] >= 0.35:
        recommendations.append(
            "📩 Send targeted retention campaign"
        )

    # If nothing specific was found
    if not recommendations:
        recommendations.append(
            "🤝 Standard customer engagement and loyalty offer"
        )

    return " | ".join(recommendations)


# ============================================================
# ADD RECOMMENDATIONS
# ============================================================

df["retention_recommendation"] = df.apply(
    get_recommendation,
    axis=1
)


# ============================================================
# TITLE
# ============================================================

st.title("📡 StayPulse")
st.subheader("Intelligent Customer Churn Prediction & Retention System")

st.markdown(
    "Use customer conditions to identify matching customers, "
    "view their churn risk, and generate personalized retention actions."
)


# ============================================================
# SIDEBAR FILTERS
# ============================================================

st.sidebar.header("🔎 Customer Filters")

# Network
network_options = sorted(df["network_generation"].dropna().unique())

selected_network = st.sidebar.multiselect(
    "Network Generation",
    network_options
)

# Plan type
plan_type_options = sorted(df["plan_type"].dropna().unique())

selected_plan_type = st.sidebar.multiselect(
    "Plan Type",
    plan_type_options
)

# Plan tier
plan_tier_options = sorted(df["plan_tier"].dropna().unique())

selected_plan_tier = st.sidebar.multiselect(
    "Plan Tier",
    plan_tier_options
)

# Contract
contract_options = sorted(df["contract_duration"].dropna().unique())

selected_contract = st.sidebar.multiselect(
    "Contract Duration",
    contract_options
)

# Payment method
payment_options = sorted(df["payment_method"].dropna().unique())

selected_payment = st.sidebar.multiselect(
    "Payment Method",
    payment_options
)

# Device
device_options = sorted(df["device_type"].dropna().unique())

selected_device = st.sidebar.multiselect(
    "Device Type",
    device_options
)

# Risk
risk_options = ["high_risk", "medium_risk", "low_risk"]

selected_risk = st.sidebar.multiselect(
    "Risk Level",
    risk_options
)


# ============================================================
# NUMERICAL FILTERS
# ============================================================

st.sidebar.subheader("📊 Numerical Conditions")

min_complaints = st.sidebar.number_input(
    "Minimum Complaints (6 months)",
    min_value=0,
    max_value=int(df["num_complaints_6mo"].max()),
    value=0
)

min_support_calls = st.sidebar.number_input(
    "Minimum Support Calls (6 months)",
    min_value=0,
    max_value=int(df["num_support_calls_6mo"].max()),
    value=0
)

min_late_payments = st.sidebar.number_input(
    "Minimum Late Payments",
    min_value=0,
    max_value=int(df["num_late_payments_6mo"].max()),
    value=0
)

min_overage = st.sidebar.number_input(
    "Minimum Overage Charges (€)",
    min_value=0.0,
    max_value=float(df["data_overage_charges_eur"].max()),
    value=0.0
)

max_call_drop = st.sidebar.number_input(
    "Maximum Call Drop Rate (%)",
    min_value=0.0,
    max_value=float(df["avg_call_drop_rate_pct"].max()),
    value=float(df["avg_call_drop_rate_pct"].max())
)

max_data_speed = st.sidebar.number_input(
    "Maximum Data Speed (Mbps)",
    min_value=0.0,
    max_value=float(df["avg_data_speed_mbps"].max()),
    value=float(df["avg_data_speed_mbps"].max())
)


# ============================================================
# APPLY FILTERS
# ============================================================

filtered = df.copy()


if selected_network:
    filtered = filtered[
        filtered["network_generation"].isin(selected_network)
    ]


if selected_plan_type:
    filtered = filtered[
        filtered["plan_type"].isin(selected_plan_type)
    ]


if selected_plan_tier:
    filtered = filtered[
        filtered["plan_tier"].isin(selected_plan_tier)
    ]


if selected_contract:
    filtered = filtered[
        filtered["contract_duration"].isin(selected_contract)
    ]


if selected_payment:
    filtered = filtered[
        filtered["payment_method"].isin(selected_payment)
    ]


if selected_device:
    filtered = filtered[
        filtered["device_type"].isin(selected_device)
    ]


if selected_risk:
    filtered = filtered[
        filtered["risk_segment"].isin(selected_risk)
    ]


filtered = filtered[
    filtered["num_complaints_6mo"] >= min_complaints
]


filtered = filtered[
    filtered["num_support_calls_6mo"] >= min_support_calls
]


filtered = filtered[
    filtered["num_late_payments_6mo"] >= min_late_payments
]


filtered = filtered[
    filtered["data_overage_charges_eur"] >= min_overage
]


filtered = filtered[
    filtered["avg_call_drop_rate_pct"] <= max_call_drop
]


filtered = filtered[
    filtered["avg_data_speed_mbps"] <= max_data_speed
]


# ============================================================
# DASHBOARD METRICS
# ============================================================

st.markdown("---")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Matching Customers",
        f"{len(filtered):,}"
    )

with col2:
    high_count = len(
        filtered[filtered["risk_segment"] == "high_risk"]
    )

    st.metric(
        "High Risk",
        f"{high_count:,}"
    )

with col3:
    if len(filtered) > 0:
        avg_probability = filtered["churn_probability"].mean()
    else:
        avg_probability = 0

    st.metric(
        "Average Churn Probability",
        f"{avg_probability:.1%}"
    )

with col4:
    if len(filtered) > 0:
        high_percentage = (
            high_count / len(filtered)
        ) * 100
    else:
        high_percentage = 0

    st.metric(
        "High-Risk %",
        f"{high_percentage:.1f}%"
    )


# ============================================================
# RESULTS
# ============================================================

st.markdown("---")

st.header("👥 Matching Customers")

if len(filtered) == 0:

    st.warning(
        "No customers match the selected conditions."
    )

else:

    display_columns = [
        "customer_id",
        "network_generation",
        "plan_type",
        "plan_tier",
        "contract_duration",
        "avg_call_drop_rate_pct",
        "avg_data_speed_mbps",
        "num_complaints_6mo",
        "num_support_calls_6mo",
        "num_late_payments_6mo",
        "data_overage_charges_eur",
        "churn_probability",
        "risk_segment",
        "retention_recommendation"
    ]

    result_table = filtered[display_columns].copy()

    result_table["churn_probability"] = (
        result_table["churn_probability"] * 100
    ).round(2)

    result_table = result_table.rename(
        columns={
            "customer_id": "Customer ID",
            "network_generation": "Network",
            "plan_type": "Plan Type",
            "plan_tier": "Plan Tier",
            "contract_duration": "Contract",
            "avg_call_drop_rate_pct": "Call Drop %",
            "avg_data_speed_mbps": "Data Speed Mbps",
            "num_complaints_6mo": "Complaints",
            "num_support_calls_6mo": "Support Calls",
            "num_late_payments_6mo": "Late Payments",
            "data_overage_charges_eur": "Overage Charges €",
            "churn_probability": "Churn Probability %",
            "risk_segment": "Risk",
            "retention_recommendation": "Retention Recommendation"
        }
    )

    st.dataframe(
        result_table,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# DOWNLOAD
# ============================================================

if len(filtered) > 0:

    csv = filtered.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download Matching Customers",
        data=csv,
        file_name="staypulse_matching_customers.csv",
        mime="text/csv"
    )


# ============================================================
# RISK SUMMARY
# ============================================================

st.markdown("---")

st.header("📊 Risk Summary")

if len(filtered) > 0:

    risk_counts = (
        filtered["risk_segment"]
        .value_counts()
        .reindex(
            ["high_risk", "medium_risk", "low_risk"],
            fill_value=0
        )
    )

    st.bar_chart(risk_counts)

else:

    st.info("Risk summary will appear when customers are found.")


# ============================================================
# PROJECT NOTE
# ============================================================

st.markdown("---")

st.caption(
    "StayPulse uses the trained telecom churn prediction model "
    "and customer-condition rules to support retention decisions."
)