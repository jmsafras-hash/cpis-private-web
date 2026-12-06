"""
Cassia Price Forecast & Procurement Intelligence System (CPIS)

Version : 1.0
Developed By : Mohamed Safras
Organization : Expo Commodities (Vietnam) Co., Ltd.
Release : July 2026
"""

def price_trend(monthly, today_price=None):
    monthly = monthly.sort_values("Purchase Date").copy()

    latest = monthly.iloc[-1]["Weighted_Price"]
    previous = monthly.iloc[-2]["Weighted_Price"]

    if today_price is None:
        compare_price = latest
        base_price = previous
    else:
        compare_price = today_price
        base_price = latest

    change = compare_price - base_price
    change_pct = (change / base_price) * 100

    if change_pct > 5:
        trend = "Strong Rising"
    elif change_pct > 2:
        trend = "Rising"
    elif change_pct < -5:
        trend = "Strong Falling"
    elif change_pct < -2:
        trend = "Falling"
    else:
        trend = "Stable"

    return trend, change, change_pct


def buying_recommendation(today_price, forecast, market, trend):
    market_gap_pct = forecast["Market Gap %"]
    next_month = forecast["Next Month"]

    forecast_gap_pct = ((next_month - today_price) / today_price) * 100

    if market_gap_pct >= 8:
        recommendation = "BUY ONLY IF REQUIRED"
        reason = (
            "Today's market price is significantly above the recent historical market level. "
            "Purchase only to cover confirmed shipment requirements or urgent short positions."
        )
    elif market_gap_pct >= 4:
        recommendation = "BUY SELECTIVELY / NEGOTIATE"
        reason = (
            "Today's market price is above the recent historical market level. "
            "Buy selectively and negotiate before covering large quantities."
        )
    elif market_gap_pct <= -4:
        recommendation = "BUY NOW / COVER REQUIREMENT"
        reason = (
            "Today's market price is below the recent historical market level. "
            "This is a favorable level to cover confirmed shipment requirements."
        )
    elif forecast_gap_pct >= 2:
        recommendation = "BUY NOW / BUY PARTIALLY"
        reason = (
            "Forecast indicates prices may move higher. "
            "Consider covering confirmed shipment requirements before the market strengthens."
        )
    elif forecast_gap_pct <= -2:
        recommendation = "BUY SELECTIVELY / MONITOR"
        reason = (
            "Forecast indicates prices may soften. "
            "If shipment coverage is not urgent, monitor the market and buy only required quantities."
        )
    else:
        recommendation = "BUY SELECTIVELY"
        reason = (
            "Today's price is close to the expected market direction. "
            "Purchase based on confirmed shipment requirements and monitor availability."
        )

    return recommendation, reason, forecast_gap_pct