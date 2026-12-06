"""
Cassia Price Forecast & Procurement Intelligence System (CPIS)

Version : 1.0
Developed By : Mohamed Safras
Organization : Expo Commodities (Vietnam) Co., Ltd.
Release : July 2026
"""

import pandas as pd


def generate_forecast(monthly, current_price):
    monthly = monthly.sort_values("Purchase Date").copy()

    latest_historical_price = monthly.iloc[-1]["Weighted_Price"]

    monthly["Change"] = monthly["Weighted_Price"].diff()
    avg_change = monthly["Change"].tail(3).mean()

    if pd.isna(avg_change):
        avg_change = 0

    price_gap = current_price - latest_historical_price

    adjusted_monthly_change = avg_change + (price_gap * 0.30)

    next_week = current_price + (adjusted_monthly_change * 0.25)
    next_month = current_price + adjusted_monthly_change
    next_quarter = current_price + (adjusted_monthly_change * 3)

    return {
        "Next Week": round(next_week, 2),
        "Next Month": round(next_month, 2),
        "Next Quarter": round(next_quarter, 2),
        "Monthly Trend": round(adjusted_monthly_change, 2),
        "Latest Historical Price": round(latest_historical_price, 2),
        "Market Gap %": round((price_gap / latest_historical_price) * 100, 2),
    }