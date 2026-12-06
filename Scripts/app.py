"""
Cassia Price Forecast & Procurement Intelligence System (CPIS)

Version : 1.0
Developed By : Mohamed Safras
Organization : Expo Commodities (Vietnam) Co., Ltd.
Release : July 2026
"""

import pandas as pd
import streamlit as st
import plotly.express as px
from datetime import datetime
from zoneinfo import ZoneInfo

from data_loader import load_workbook, demo_data
from market_analysis import (
    grade_summary,
    supplier_summary,
    monthly_market,
    monthly_market_by_grade,
)
from seasonality import get_market_information
from recommendation import price_trend, buying_recommendation
from risk_engine import calculate_market_risk
from forecast_engine import generate_forecast
from dashboard import export_excel_report
from auth import require_login


st.set_page_config(page_title="CPIS Dashboard", layout="wide")

# Fail closed before rendering any dashboard content or accepting uploads.
require_login()

st.title("Cassia Price Forecast & Procurement Intelligence System")


# =========================
# Formatting Helpers
# =========================
def format_price(x):
    return f"{x:,.0f}"


def format_qty(x):
    return f"{x:,.2f}"


def format_int(x):
    return f"{x:,.0f}"


def format_table_numbers(data):
    data = data.copy()

    price_cols = ["Price", "Weighted_Price", "Avg_Price", "Min_Price", "Max_Price"]
    qty_cols = ["Quantity", "Total_Qty"]
    int_cols = ["Purchases"]

    for col in price_cols:
        if col in data.columns:
            data[col] = data[col].map(format_price)

    for col in qty_cols:
        if col in data.columns:
            data[col] = data[col].map(format_qty)

    for col in int_cols:
        if col in data.columns:
            data[col] = data[col].map(format_int)

    return data


# =========================
# Load Data
# =========================
st.caption("Private Web Edition • v2.1 secure login")
st.sidebar.header("Data source")
source = st.sidebar.radio("Choose data", ["Upload workbook", "Synthetic demo"])
if source == "Synthetic demo":
    df, calendar = demo_data()
    st.warning("SYNTHETIC DEMO — all purchase records and calendar assumptions are artificial. Do not use for purchasing decisions.")
else:
    st.info("Upload only company-approved data. Files are processed on the hosting server for this session; no shared database or persistent data storage is configured.")
    workbook = st.sidebar.file_uploader("CPIS Excel workbook (.xlsx)", type=["xlsx"])
    if workbook is None:
        st.info("Upload your original CPIS workbook with Purchase_Data and Market_Calendar sheets, or select Synthetic demo.")
        st.stop()
    try:
        df, calendar = load_workbook(workbook)
    except (ValueError, KeyError, OSError) as exc:
        st.error(f"Workbook could not be read: {exc}")
        st.stop()
    except Exception:
        st.error("Unable to read workbook. Check that it is a valid, unencrypted .xlsx file.")
        st.stop()

st.sidebar.caption("Unit price must be in VND/kg; quantity must be in kg. No automatic unit conversion is applied.")


# =========================
# Sidebar Filters
# =========================
st.sidebar.header("Filters")

grades = ["All"] + sorted(df["Grade"].dropna().unique().tolist())
selected_grade = st.sidebar.selectbox("Grade", grades)

suppliers = ["All"] + sorted(df["Supplier"].dropna().unique().tolist())
selected_supplier = st.sidebar.selectbox("Supplier", suppliers)

min_date = df["Purchase Date"].min().date()
max_date = df["Purchase Date"].max().date()

date_range = st.sidebar.date_input(
    "Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)


# =========================
# Apply Filters
# =========================
filtered_df = df.copy()

if selected_grade != "All":
    filtered_df = filtered_df[filtered_df["Grade"] == selected_grade]

if selected_supplier != "All":
    filtered_df = filtered_df[filtered_df["Supplier"] == selected_supplier]

if len(date_range) != 2:
    st.info("Select both dates to apply the date filter.")
    st.stop()

if len(date_range) == 2:
    start_date, end_date = date_range
    filtered_df = filtered_df[
        (filtered_df["Purchase Date"].dt.date >= start_date)
        & (filtered_df["Purchase Date"].dt.date <= end_date)
    ]

if filtered_df.empty:
    st.error("No data available for the selected filters.")
    st.stop()


# =========================
# Analysis
# =========================
grade_data = grade_summary(filtered_df)
supplier_data = supplier_summary(filtered_df)
monthly = monthly_market(filtered_df)
monthly_grade = monthly_market_by_grade(filtered_df)

if len(monthly) < 2:
    st.error("Not enough monthly data for trend and forecast calculation.")
    st.stop()

latest_price = monthly.sort_values("Purchase Date").iloc[-1]["Weighted_Price"]


# =========================
# Today's Market Input
# =========================
st.sidebar.header("Today's Market")

today_price = st.sidebar.number_input(
    "Current Market Price",
    min_value=1,
    value=max(1, int(round(latest_price))),
    step=100,
    format="%d",
)


# =========================
# Forecast + Intelligence
# =========================
forecast = generate_forecast(monthly, today_price)

trend, change, change_pct = price_trend(monthly, today_price)

as_of = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh"))
current_month = as_of.month
market = get_market_information(calendar, current_month)

recommendation, reason, forecast_gap_pct = buying_recommendation(
    today_price,
    forecast,
    market,
    trend,
)

risk = calculate_market_risk(market, trend, forecast["Market Gap %"])


# =========================
# Main Decision Section
# =========================
st.header("Today’s Market Decision")

k1, k2, k3, k4 = st.columns(4)

k1.metric("Today's Market Price", f"{today_price:,.0f} VND")
k2.metric("Next Week Forecast", f"{forecast['Next Week']:,.0f} VND")
k3.metric("Next Month Forecast", f"{forecast['Next Month']:,.0f} VND")
k4.metric("Next Quarter Forecast", f"{forecast['Next Quarter']:,.0f} VND")

k5, k6, k7, k8 = st.columns(4)

k5.metric("Market Trend", trend, f"{change_pct:+.2f}%")
k6.metric("Market Risk", risk["Level"], f"{risk['Score']:.1f} / 100")
k7.metric("Season", market["Season"])
k8.metric("Recommendation", recommendation)

st.info(reason)
st.caption("Forecasts are rule-based estimates, not live market data or statistically validated predictions. The market price defaults to the latest filtered monthly average; enter a current quote before acting.")
st.caption(f"Latest included purchase: {filtered_df['Purchase Date'].max():%d %b %Y} | Scenario date: {as_of:%d %b %Y} (Vietnam time)")

st.divider()


# =========================
# Forecast Summary Table
# =========================
st.subheader("Forecast Summary")

forecast_table = pd.DataFrame({
    "Period": ["Today", "Next Week", "Next Month", "Next Quarter"],
    "Price": [
        today_price,
        forecast["Next Week"],
        forecast["Next Month"],
        forecast["Next Quarter"],
    ],
})

forecast_display = format_table_numbers(forecast_table)

st.dataframe(
    forecast_display.style.set_properties(**{"text-align": "right"}),
    use_container_width=True,
    hide_index=True,
)


# =========================
# Forecast Chart
# =========================
st.subheader("Historical Price + Forecast")

last_month = pd.Timestamp(as_of.date())

forecast_df = pd.DataFrame({
    "Purchase Date": [
        last_month,
        last_month + pd.DateOffset(weeks=1),
        last_month + pd.DateOffset(months=1),
        last_month + pd.DateOffset(months=3),
    ],
    "Weighted_Price": [
        today_price,
        forecast["Next Week"],
        forecast["Next Month"],
        forecast["Next Quarter"],
    ],
    "Type": ["Today", "Forecast", "Forecast", "Forecast"],
})

historical_df = monthly.copy()
historical_df["Type"] = "Historical"

combined_chart_df = pd.concat(
    [
        historical_df[["Purchase Date", "Weighted_Price", "Type"]],
        forecast_df,
    ],
    ignore_index=True,
)

fig_forecast = px.line(
    combined_chart_df,
    x="Purchase Date",
    y="Weighted_Price",
    color="Type",
    markers=True,
    title="Cassia Historical Market Price and Forecast",
)

fig_forecast.update_layout(
    xaxis_title="Month",
    yaxis_title="Weighted Price",
    hovermode="x unified",
)

fig_forecast.update_yaxes(tickformat=",.0f")

st.plotly_chart(fig_forecast, use_container_width=True)


# =========================
# Monthly Grade Chart
# =========================
st.subheader("Monthly Price by Grade")

fig_grade = px.line(
    monthly_grade,
    x="Purchase Date",
    y="Weighted_Price",
    color="Grade",
    markers=True,
    title="Monthly Weighted Price by Grade",
)

fig_grade.update_layout(
    xaxis_title="Month",
    yaxis_title="Weighted Price",
    hovermode="x unified",
)

fig_grade.update_yaxes(tickformat=",.0f")

st.plotly_chart(fig_grade, use_container_width=True)


# =========================
# Supplier Quantity Ranking
# =========================
st.subheader("Supplier Quantity Ranking")

supplier_qty = (
    filtered_df.groupby("Supplier")
    .agg(Total_Qty=("Quantity", "sum"))
    .reset_index()
    .sort_values("Total_Qty", ascending=False)
)

fig_supplier = px.bar(
    supplier_qty,
    x="Total_Qty",
    y="Supplier",
    orientation="h",
    title="Total Quantity Purchased by Supplier",
)

fig_supplier.update_layout(
    xaxis_title="Total Quantity",
    yaxis_title="Supplier",
)

fig_supplier.update_xaxes(tickformat=",.2f")

st.plotly_chart(fig_supplier, use_container_width=True)


# =========================
# Analysis Tables
# =========================
st.subheader("Grade Summary")

grade_display = format_table_numbers(grade_data)

st.dataframe(
    grade_display.style.set_properties(**{"text-align": "right"}),
    use_container_width=True,
    hide_index=True,
)

st.subheader("Supplier Summary")

supplier_display = format_table_numbers(supplier_data)

st.dataframe(
    supplier_display.style.set_properties(**{"text-align": "right"}),
    use_container_width=True,
    hide_index=True,
)


# =========================
# Seasonal Advice
# =========================
st.subheader("Seasonal Market Intelligence")

st.write(f"**Expected Direction:** {market['Direction']}")
st.write(f"**Risk Level:** {market['Risk']}")

st.info(market["Advice"])


# =========================
# Excel Report
# =========================
output_file = export_excel_report(
    grade_data,
    supplier_data,
    monthly,
    monthly_grade,
    market,
    today_price,
    forecast,
    recommendation,
    reason,
    trend,
    change_pct,
    risk,
)

st.markdown("---")

st.download_button(
    "📥 Download CPIS Report",
    data=output_file,
    file_name="CPIS_Demo_Report.xlsx" if source == "Synthetic demo" else "CPIS_Report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)


# =========================
# Footer
# =========================
st.markdown("---")

st.caption(
    "Cassia Price Forecast & Procurement Intelligence System (CPIS) v2.0 migration preview | "
    "Internal Procurement Decision Support Tool | "
    "Developed by Mohamed Safras"
)