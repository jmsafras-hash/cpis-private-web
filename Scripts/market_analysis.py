"""
Cassia Price Forecast & Procurement Intelligence System (CPIS)

Version : 1.0
Developed By : Mohamed Safras
Organization : Expo Commodities (Vietnam) Co., Ltd.
Release : July 2026
"""

import pandas as pd


def grade_summary(df):
    return (
        df.groupby("Grade")
        .agg(
            Purchases=("Unit Price", "count"),
            Total_Qty=("Quantity", "sum"),
            Avg_Price=("Unit Price", "mean"),
            Min_Price=("Unit Price", "min"),
            Max_Price=("Unit Price", "max"),
        )
        .reset_index()
    )


def supplier_summary(df):
    return (
        df.groupby(["Supplier", "Grade"])
        .agg(
            Purchases=("Unit Price", "count"),
            Total_Qty=("Quantity", "sum"),
            Avg_Price=("Unit Price", "mean"),
            Min_Price=("Unit Price", "min"),
            Max_Price=("Unit Price", "max"),
        )
        .reset_index()
        .sort_values(["Grade", "Avg_Price"])
    )


def monthly_market(df):
    monthly = (
        df.groupby(pd.Grouper(key="Purchase Date", freq="ME"))
        .agg(
            Total_Value=("Value", "sum"),
            Total_Qty=("Quantity", "sum"),
        )
        .reset_index()
    )

    monthly = monthly[monthly["Total_Qty"] > 0].copy()
    monthly["Weighted_Price"] = monthly["Total_Value"] / monthly["Total_Qty"]

    return monthly


def monthly_market_by_grade(df):
    monthly_grade = (
        df.groupby([pd.Grouper(key="Purchase Date", freq="ME"), "Grade"])
        .agg(
            Total_Value=("Value", "sum"),
            Total_Qty=("Quantity", "sum"),
        )
        .reset_index()
    )

    monthly_grade = monthly_grade[monthly_grade["Total_Qty"] > 0].copy()
    monthly_grade["Weighted_Price"] = monthly_grade["Total_Value"] / monthly_grade["Total_Qty"]

    return monthly_grade