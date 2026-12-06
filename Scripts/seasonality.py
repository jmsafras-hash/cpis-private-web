"""
Cassia Price Forecast & Procurement Intelligence System (CPIS)

Version : 1.0
Developed By : Mohamed Safras
Organization : Expo Commodities (Vietnam) Co., Ltd.
Release : July 2026
"""

def get_market_information(calendar, month):
    row = calendar[calendar["Month"] == month].iloc[0]

    return {
        "Season": row["Season"],
        "Direction": row["Expected_Direction"],
        "Risk": row["Risk_Level"],
        "Advice": row["Advice"],
    }