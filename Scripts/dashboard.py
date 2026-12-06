"""
Cassia Price Forecast & Procurement Intelligence System (CPIS)

Version : 1.0
Developed By : Mohamed Safras
Organization : Expo Commodities (Vietnam) Co., Ltd.
Release : July 2026
"""

from io import BytesIO
import pandas as pd


def export_excel_report(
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
):
    output_file = BytesIO()

    summary = pd.DataFrame({
        "Item": [
            "Today's Market Price",
            "Next Week Forecast",
            "Next Month Forecast",
            "Next Quarter Forecast",
            "Season",
            "Expected Direction",
            "Risk Level",
            "Buying Advice",
            "Current Price Trend",
            "Monthly Change %",
            "Recommendation",
            "Reason",
            "Risk Score",
            "Overall Risk",
        ],
        "Value": [
            today_price,
            forecast["Next Week"],
            forecast["Next Month"],
            forecast["Next Quarter"],
            market["Season"],
            market["Direction"],
            market["Risk"],
            market["Advice"],
            trend,
            round(change_pct, 2),
            recommendation,
            reason,
            risk["Score"],
            risk["Level"],
        ],
    })

    with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
        summary.to_excel(writer, sheet_name="Executive Summary", index=False)
        grade_data.to_excel(writer, sheet_name="Grade Summary", index=False)
        supplier_data.to_excel(writer, sheet_name="Supplier Summary", index=False)
        monthly.to_excel(writer, sheet_name="Monthly Market", index=False)
        monthly_grade.to_excel(writer, sheet_name="Monthly Grade", index=False)

    return output_file.getvalue()