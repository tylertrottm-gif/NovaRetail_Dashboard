import streamlit as st
import pandas as pd
import plotly.express as px


st.set_page_config(
    page_title="NovaRetail Customer Intelligence Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 NovaRetail Customer Intelligence Dashboard")

st.caption(
    "Interactive Business Intelligence Dashboard for Customer Behavior, Revenue Performance, and Retention Analysis"
)

st.write(
    "Explore customer revenue, behavioral segments, engagement risk, "
    "and growth opportunities across NovaRetail."
)
@st.cache_data
def load_data():
    df = pd.read_excel("NR_dataset.xlsx")
    return df


try:
    df = load_data()
except FileNotFoundError:
    st.error(
        "NR_dataset.xlsx was not found. "
        "Make sure the dataset is in the same folder as app.py."
    )
    st.stop()
except Exception as error:
    st.error(f"An error occurred while loading the dataset: {error}")
    st.stop()
required_columns = [
    "label",
    "CustomerID",
    "TransactionID",
    "TransactionDate",
    "ProductCategory",
    "PurchaseAmount",
    "CustomerAgeGroup",
    "CustomerGender",
    "CustomerRegion",
    "CustomerSatisfaction",
    "RetailChannel"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    st.error(
        f"Missing required columns: {', '.join(missing_columns)}"
    )
    st.stop()
df["TransactionDate"] = pd.to_datetime(
    df["TransactionDate"],
    errors="coerce"
)

df["PurchaseAmount"] = pd.to_numeric(
    df["PurchaseAmount"],
    errors="coerce"
)

df["CustomerSatisfaction"] = pd.to_numeric(
    df["CustomerSatisfaction"],
    errors="coerce"
)

df = df.dropna(
    subset=[
        "CustomerID",
        "TransactionID",
        "TransactionDate",
        "PurchaseAmount",
        "label"
    ]
)

text_columns = [
    "label",
    "ProductCategory",
    "CustomerAgeGroup",
    "CustomerGender",
    "CustomerRegion",
    "RetailChannel"
]

for column in text_columns:
    df[column] = df[column].astype(str).str.strip()
df = df[
    df["CustomerSatisfaction"].between(1, 5)
]
df = df.drop_duplicates(
    subset="TransactionID",
    keep="first"
)
dataset_latest_date = df["TransactionDate"].max()
st.sidebar.header("Dashboard Filters")
minimum_date = df["TransactionDate"].min().date()
maximum_date = df["TransactionDate"].max().date()

selected_dates = st.sidebar.date_input(
    "Transaction Date Filter",
    value=(minimum_date, maximum_date),
    min_value=minimum_date,
    max_value=maximum_date
)
segment_options = sorted(
    df["label"].dropna().unique()
)

selected_segments = st.sidebar.multiselect(
    "Customer Segment",
    options=segment_options,
    default=segment_options
)
region_options = sorted(
    df["CustomerRegion"].dropna().unique()
)

selected_regions = st.sidebar.multiselect(
    "Customer Region",
    options=region_options,
    default=region_options
)
category_options = sorted(
    df["ProductCategory"].dropna().unique()
)

selected_categories = st.sidebar.multiselect(
    "Product Category",
    options=category_options,
    default=category_options
)
channel_options = sorted(
    df["RetailChannel"].dropna().unique()
)

selected_channels = st.sidebar.multiselect(
    "Retail Channel",
    options=channel_options,
    default=channel_options
)
age_options = sorted(
    df["CustomerAgeGroup"].dropna().unique()
)

selected_age_groups = st.sidebar.multiselect(
    "Customer Age Group",
    options=age_options,
    default=age_options
)
gender_options = sorted(
    df["CustomerGender"].dropna().unique()
)

selected_genders = st.sidebar.multiselect(
    "Customer Gender",
    options=gender_options,
    default=gender_options
)
filtered_df = df.copy()
if len(selected_dates) == 2:
    start_date = pd.to_datetime(selected_dates[0])
    end_date = pd.to_datetime(selected_dates[1])

    filtered_df = filtered_df[
        filtered_df["TransactionDate"].between(
            start_date,
            end_date
        )
    ]
filtered_df = filtered_df[
    filtered_df["label"].isin(selected_segments)
    & filtered_df["CustomerRegion"].isin(selected_regions)
    & filtered_df["ProductCategory"].isin(selected_categories)
    & filtered_df["RetailChannel"].isin(selected_channels)
    & filtered_df["CustomerAgeGroup"].isin(selected_age_groups)
    & filtered_df["CustomerGender"].isin(selected_genders)
]
if filtered_df.empty:
    st.warning(
        "No records match the selected filters. "
        "Please adjust your filter selections."
    )
    st.stop()
if filtered_df.empty:
    st.warning(
        "No records match the selected filters. "
        "Please adjust your filter selections."
    )
    st.stop()
st.header("📈 Executive Overview")

total_revenue = filtered_df["PurchaseAmount"].sum()

total_customers = filtered_df["CustomerID"].nunique()

total_transactions = filtered_df["TransactionID"].nunique()

average_transaction = filtered_df["PurchaseAmount"].mean()

revenue_per_customer = (
    total_revenue / total_customers
    if total_customers > 0
    else 0
)

average_satisfaction = filtered_df["CustomerSatisfaction"].mean()
kpi1, kpi2, kpi3 = st.columns(3)

with kpi1:
    st.metric(
        "Total Revenue",
        f"${total_revenue:,.2f}"
    )

with kpi2:
    st.metric(
        "Distinct Customers",
        f"{total_customers:,}"
    )

with kpi3:
    st.metric(
        "Distinct Transactions",
        f"{total_transactions:,}"
    )
kpi4, kpi5, kpi6 = st.columns(3)

with kpi4:
    st.metric(
        "Average Transaction Value",
        f"${average_transaction:,.2f}"
    )

with kpi5:
    st.metric(
        "Revenue per Customer",
        f"${revenue_per_customer:,.2f}"
    )

with kpi6:
    st.metric(
        "Average Satisfaction",
        f"{average_satisfaction:.2f} / 5"
    )
st.divider()
st.header("👥 Customer Segment Performance")
segment_revenue = (
    filtered_df.groupby("label", as_index=False)["PurchaseAmount"]
    .sum()
    .sort_values("PurchaseAmount", ascending=True)
)
fig_segment_revenue = px.bar(
    segment_revenue,
    x="PurchaseAmount",
    y="label",
    orientation="h",
    title="Total Revenue by Customer Segment",
    labels={
        "PurchaseAmount": "Revenue",
        "label": "Customer Segment"
    },
    text_auto=".3s"
)

fig_segment_revenue.update_xaxes(
    tickprefix="$",
    tickformat=",.0f"
)

fig_segment_revenue.update_traces(
    hovertemplate=(
        "Segment: %{y}<br>"
        "Revenue: $%{x:,.2f}"
        "<extra></extra>"
    )
)
segment_customers = (
    filtered_df.groupby("label")["CustomerID"]
    .nunique()
    .reset_index(name="CustomerCount")
    .sort_values("CustomerCount", ascending=False)
)
fig_segment_customers = px.bar(
    segment_customers,
    x="label",
    y="CustomerCount",
    title="Distinct Customers by Segment",
    labels={
        "label": "Customer Segment",
        "CustomerCount": "Distinct Customers"
    },
    text_auto=True
)

fig_segment_customers.update_traces(
    hovertemplate=(
        "Segment: %{x}<br>"
        "Customers: %{y:,}"
        "<extra></extra>"
    )
)
segment_chart1, segment_chart2 = st.columns(2)

with segment_chart1:
    st.plotly_chart(
        fig_segment_revenue,
        use_container_width=True
    )

with segment_chart2:
    st.plotly_chart(
        fig_segment_customers,
        use_container_width=True
    )
filtered_df = filtered_df.copy()

daily_revenue = (
    filtered_df.groupby(
        ["TransactionDate", "label"],
        as_index=False
    )["PurchaseAmount"]
    .sum()
    .sort_values("TransactionDate")
)

daily_revenue = (
    filtered_df.groupby(
        ["TransactionDate", "label"],
        as_index=False
    )["PurchaseAmount"]
    .sum()
    .sort_values("TransactionDate")
)

fig_revenue_trend = px.line(
    daily_revenue,
    x="TransactionDate",
    y="PurchaseAmount",
    color="label",
    markers=True,
    title="Daily Revenue Trend by Customer Segment",
    labels={
        "TransactionDate": "Transaction Date",
        "PurchaseAmount": "Revenue",
        "label": "Customer Segment"
    }
)

fig_revenue_trend.update_yaxes(
    tickprefix="$",
    tickformat=",.0f"
)

fig_revenue_trend.update_xaxes(
    tickformat="%b %d"
)

fig_revenue_trend.update_traces(
    hovertemplate=(
        "Date: %{x|%B %d, %Y}<br>"
        "Revenue: $%{y:,.2f}"
        "<extra></extra>"
    )
)

st.plotly_chart(
    fig_revenue_trend,
    use_container_width=True,
    key="daily_revenue_trend"
)

st.divider()
st.header("🌎 Market and Product Performance")
regional_revenue = (
    filtered_df.groupby(
        ["CustomerRegion", "label"],
        as_index=False
    )["PurchaseAmount"]
    .sum()
)
fig_region = px.bar(
    regional_revenue,
    x="CustomerRegion",
    y="PurchaseAmount",
    color="label",
    barmode="stack",
    title="Revenue by Region and Customer Segment",
    labels={
        "CustomerRegion": "Customer Region",
        "PurchaseAmount": "Revenue",
        "label": "Customer Segment"
    }
)

fig_region.update_yaxes(
    tickprefix="$",
    tickformat=",.0f"
)

fig_region.update_traces(
    hovertemplate=(
        "Region: %{x}<br>"
        "Revenue: $%{y:,.2f}"
        "<extra></extra>"
    )
)
channel_revenue = (
    filtered_df.groupby(
        ["RetailChannel", "label"],
        as_index=False
    )["PurchaseAmount"]
    .sum()
)
fig_channel = px.bar(
    channel_revenue,
    x="RetailChannel",
    y="PurchaseAmount",
    color="label",
    barmode="group",
    title="Revenue by Retail Channel and Customer Segment",
    labels={
        "RetailChannel": "Retail Channel",
        "PurchaseAmount": "Revenue",
        "label": "Customer Segment"
    }
)

fig_channel.update_yaxes(
    tickprefix="$",
    tickformat=",.0f"
)

fig_channel.update_traces(
    hovertemplate=(
        "Channel: %{x}<br>"
        "Revenue: $%{y:,.2f}"
        "<extra></extra>"
    )
)
market_chart1, market_chart2 = st.columns(2)

with market_chart1:
    st.plotly_chart(
        fig_region,
        use_container_width=True,
        key="regional_revenue_chart"
    )

with market_chart2:
    st.plotly_chart(
        fig_channel,
        use_container_width=True,
        key="channel_revenue_chart"
    )
category_segment_revenue = filtered_df.pivot_table(
    index="ProductCategory",
    columns="label",
    values="PurchaseAmount",
    aggfunc="sum",
    fill_value=0
)
fig_category_heatmap = px.imshow(
    category_segment_revenue,
    text_auto=".3s",
    aspect="auto",
    title="Revenue by Product Category and Customer Segment",
    labels={
        "x": "Customer Segment",
        "y": "Product Category",
        "color": "Revenue"
    }
)
fig_category_heatmap.update_traces(
    hovertemplate=(
        "Segment: %{x}<br>"
        "Product Category: %{y}<br>"
        "Revenue: $%{z:,.2f}"
        "<extra></extra>"
    )
)
st.plotly_chart(
    fig_category_heatmap,
    use_container_width=True,
    key="category_segment_heatmap"
)

st.divider()
st.header("⭐ Customer Experience and Demographics")
satisfaction_summary = (
    filtered_df.groupby(
        "label",
        as_index=False
    )["CustomerSatisfaction"]
    .mean()
)

fig_satisfaction = px.bar(
    satisfaction_summary,
    x="label",
    y="CustomerSatisfaction",
    color="label",
    title="Average Customer Satisfaction by Segment",
    labels={
        "label": "Customer Segment",
        "CustomerSatisfaction": "Average Satisfaction"
    },
    text_auto=".2f"
)

fig_satisfaction.update_yaxes(
    range=[0, 5]
)

fig_satisfaction.update_layout(
    showlegend=False
)

fig_satisfaction.update_traces(
    hovertemplate=(
        "Segment: %{x}<br>"
        "Average Satisfaction: %{y:.2f}"
        "<extra></extra>"
    )
)
age_revenue = (
    filtered_df.groupby(
        "CustomerAgeGroup",
        as_index=False
    )["PurchaseAmount"]
    .sum()
    .sort_values("PurchaseAmount", ascending=False)
)
fig_age_revenue = px.bar(
    age_revenue,
    x="CustomerAgeGroup",
    y="PurchaseAmount",
    title="Revenue by Customer Age Group",
    labels={
        "CustomerAgeGroup": "Customer Age Group",
        "PurchaseAmount": "Revenue"
    },
    text_auto=".3s"
)

fig_age_revenue.update_yaxes(
    tickprefix="$",
    tickformat=",.0f"
)

fig_age_revenue.update_traces(
    hovertemplate=(
        "Age Group: %{x}<br>"
        "Revenue: $%{y:,.2f}"
        "<extra></extra>"
    )
)
experience_chart1, experience_chart2 = st.columns(2)

with experience_chart1:
    st.plotly_chart(
        fig_satisfaction,
        use_container_width=True,
        key="satisfaction_chart"
    )

with experience_chart2:
    st.plotly_chart(
        fig_age_revenue,
        use_container_width=True,
        key="age_revenue_chart"
    )

st.divider()
st.header("🔍 Customer-Level Analysis")
customer_summary = (
    filtered_df.groupby("CustomerID")
    .agg(
        Segment=("label", "first"),
        TotalRevenue=("PurchaseAmount", "sum"),
        TransactionCount=("TransactionID", "nunique"),
        AverageTransaction=("PurchaseAmount", "mean"),
        AverageSatisfaction=("CustomerSatisfaction", "mean"),
        MostRecentPurchase=("TransactionDate", "max")
    )
    .reset_index()
)
customer_summary["DaysSinceLastPurchase"] = (
    dataset_latest_date
    - customer_summary["MostRecentPurchase"]
).dt.days
primary_category = (
    filtered_df.groupby("CustomerID")["ProductCategory"]
    .agg(
        lambda values: (
            values.mode().iloc[0]
            if not values.mode().empty
            else "Unknown"
        )
    )
    .reset_index(name="PrimaryProductCategory")
)
primary_channel = (
    filtered_df.groupby("CustomerID")["RetailChannel"]
    .agg(
        lambda values: (
            values.mode().iloc[0]
            if not values.mode().empty
            else "Unknown"
        )
    )
    .reset_index(name="PrimaryRetailChannel")
)
customer_summary = customer_summary.merge(
    primary_category,
    on="CustomerID",
    how="left"
)

customer_summary = customer_summary.merge(
    primary_channel,
    on="CustomerID",
    how="left"
)
customer_summary = customer_summary.sort_values(
    "TotalRevenue",
    ascending=False
)
customer_display = customer_summary.copy()

customer_display["TotalRevenue"] = customer_display[
    "TotalRevenue"
].map("${:,.2f}".format)

customer_display["AverageTransaction"] = customer_display[
    "AverageTransaction"
].map("${:,.2f}".format)

customer_display["AverageSatisfaction"] = customer_display[
    "AverageSatisfaction"
].round(2)

customer_display["MostRecentPurchase"] = customer_display[
    "MostRecentPurchase"
].dt.strftime("%Y-%m-%d")
st.subheader("Top Revenue-Generating Customers")

st.dataframe(
    customer_display,
    use_container_width=True,
    hide_index=True
)
st.divider()
st.header("🚨 Customer Retention Risk")
satisfaction_threshold = (
    customer_summary["AverageSatisfaction"].mean()
)

recency_threshold = (
    customer_summary["DaysSinceLastPurchase"].median()
)
def assign_risk_level(row):
    if (
        row["Segment"] == "Decline"
        and (
            row["AverageSatisfaction"] < satisfaction_threshold
            or row["DaysSinceLastPurchase"] > recency_threshold
        )
    ):
        return "High Risk"

    if (
        row["Segment"] == "Decline"
        or (
            row["Segment"] == "Stable"
            and row["AverageSatisfaction"] < satisfaction_threshold
        )
    ):
        return "Moderate Risk"

    return "Low Risk"
customer_summary["RiskLevel"] = customer_summary.apply(
    assign_risk_level,
    axis=1
)
at_risk_customers = customer_summary[
    customer_summary["RiskLevel"].isin(
        ["High Risk", "Moderate Risk"]
    )
].copy()
risk_order = {
    "High Risk": 1,
    "Moderate Risk": 2
}

at_risk_customers["RiskOrder"] = (
    at_risk_customers["RiskLevel"].map(risk_order)
)

at_risk_customers = at_risk_customers.sort_values(
    ["RiskOrder", "TotalRevenue"],
    ascending=[True, False]
)

at_risk_customers = at_risk_customers.drop(
    columns="RiskOrder"
)
risk_display = at_risk_customers.copy()

risk_display["TotalRevenue"] = risk_display[
    "TotalRevenue"
].map("${:,.2f}".format)

risk_display["AverageTransaction"] = risk_display[
    "AverageTransaction"
].map("${:,.2f}".format)

risk_display["AverageSatisfaction"] = risk_display[
    "AverageSatisfaction"
].round(2)

risk_display["MostRecentPurchase"] = risk_display[
    "MostRecentPurchase"
].dt.strftime("%Y-%m-%d")
st.subheader("Customers Requiring Retention Attention")

st.caption(
    "Risk levels are descriptive, rule-based indicators based on "
    "customer segment, satisfaction, and purchase recency. "
    "They are not predictive model results."
)

if at_risk_customers.empty:
    st.success(
        "No customers meet the current High Risk or Moderate Risk rules."
    )
else:
    st.dataframe(
        risk_display,
        use_container_width=True,
        hide_index=True
    )
customer_csv = customer_summary.to_csv(
    index=False
).encode("utf-8")
risk_csv = at_risk_customers.to_csv(
    index=False
).encode("utf-8")
download1, download2 = st.columns(2)

with download1:
    st.download_button(
        label="Download Customer Summary",
        data=customer_csv,
        file_name="novaretail_customer_summary.csv",
        mime="text/csv",
        use_container_width=True
    )

with download2:
    st.download_button(
        label="Download At-Risk Customers",
        data=risk_csv,
        file_name="novaretail_at_risk_customers.csv",
        mime="text/csv",
        use_container_width=True
    )

st.divider()
st.header("💡 Key Business Insights")
segment_totals = (
    filtered_df.groupby("label")["PurchaseAmount"]
    .sum()
)

top_segment = segment_totals.idxmax()
top_segment_revenue = segment_totals.max()
region_totals = (
    filtered_df.groupby("CustomerRegion")["PurchaseAmount"]
    .sum()
)

top_region = region_totals.idxmax()
top_region_revenue = region_totals.max()
category_totals = (
    filtered_df.groupby("ProductCategory")["PurchaseAmount"]
    .sum()
)

top_category = category_totals.idxmax()
top_category_revenue = category_totals.max()
channel_totals = (
    filtered_df.groupby("RetailChannel")["PurchaseAmount"]
    .sum()
)

top_channel = channel_totals.idxmax()
top_channel_revenue = channel_totals.max()
decline_customers = customer_summary[
    customer_summary["Segment"] == "Decline"
]["CustomerID"].nunique()

decline_percentage = (
    decline_customers / total_customers * 100
    if total_customers > 0
    else 0
)
segment_satisfaction = (
    filtered_df.groupby("label")["CustomerSatisfaction"]
    .mean()
)

lowest_satisfaction_segment = segment_satisfaction.idxmin()
lowest_satisfaction_score = segment_satisfaction.min()
st.markdown(
    f"""
- **{top_segment}** is the highest-revenue segment, generating
  **${top_segment_revenue:,.2f}** under the current filters.
- **{top_region}** is the strongest region, generating
  **${top_region_revenue:,.2f}**.
- **{top_category}** is the highest-revenue product category,
  producing **${top_category_revenue:,.2f}**.
- **{top_channel}** is the stronger sales channel, generating
  **${top_channel_revenue:,.2f}**.
- Approximately **{decline_percentage:.1f}%** of filtered customers
  are classified as Decline.
- **{lowest_satisfaction_segment}** has the lowest average satisfaction
  at **{lowest_satisfaction_score:.2f} out of 5**.
"""
)
st.header("🎯 Recommended Actions")
st.markdown(
    f"""
1. **Prioritize high-value Decline customers.** Focus retention outreach
   on Decline customers with meaningful historical revenue, low satisfaction,
   or longer purchase inactivity.

2. **Develop Promising customers.** Use targeted offers and personalized
   recommendations to move Promising customers toward the Growth segment.

3. **Invest in strong markets.** Current results indicate that
   **{top_region}**, **{top_category}**, and **{top_channel}**
   represent strong areas for commercial investment.

4. **Address satisfaction concerns.** Review customer experience issues
   affecting the **{lowest_satisfaction_segment}** segment and identify
   opportunities to improve service recovery and engagement.

5. **Use cross-selling campaigns.** Recommend related products based on
   customers' primary categories and preferred retail channels.
"""
)
with st.expander("Methodology and Calculation Notes"):
    st.write(
        """
        Revenue is calculated as the sum of PurchaseAmount. Customer counts
        use distinct CustomerID values, while transaction counts use distinct
        TransactionID values.

        Customer-level metrics are created by aggregating transaction records
        by CustomerID. Total revenue, transaction count, average transaction
        value, average satisfaction, most recent purchase date, primary product
        category, and primary retail channel are calculated for each customer.

        Days since last purchase is calculated using the latest transaction date
        in the complete dataset as the reference date.

        High Risk and Moderate Risk classifications are descriptive rules based
        on behavioral segment, satisfaction, and recency. They are intended to
        support exploration and should not be interpreted as predictive-model
        results.

        All dashboard charts, KPIs, tables, insights, and recommendations respond
        to the selected filters.
        """
    )
####################################################
# Executive Dashboard Summary
####################################################

st.divider()

st.header("📌 Executive Summary")

st.success(
    f"""
NovaRetail currently has **{total_customers:,}** active customers represented in
the filtered dataset with **${total_revenue:,.2f}** in total revenue across
**{total_transactions:,}** transactions.

The **{top_segment}** customer segment currently contributes the highest revenue,
while **{top_region}** is the strongest performing geographic region.

The **{top_channel}** sales channel currently generates the most revenue and
**{top_category}** is the strongest product category.

Approximately **{decline_percentage:.1f}%** of customers belong to the Decline
segment, indicating potential opportunities for targeted retention initiatives.
"""
)
st.sidebar.divider()

st.sidebar.markdown("### Dashboard Information")

st.sidebar.info(
    """
**NovaRetail Customer Intelligence Dashboard**

This dashboard allows interactive analysis of:

- Customer Segments
- Revenue Performance
- Regional Performance
- Product Categories
- Customer Satisfaction
- Customer Retention Risk

Built with **Python**, **Streamlit**, and **Plotly**.
"""
)
st.sidebar.caption(
    "Tip: Select multiple filters or clear selections to explore different customer groups."
)
