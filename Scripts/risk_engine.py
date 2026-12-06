"""
Cassia Price Forecast & Procurement Intelligence System (CPIS)

Module : Risk Engine
Purpose : Calculate procurement market risk based on season, trend and market conditions.

Version : 1.0
Developed By : Mohamed Safras
Organization : Expo Commodities (Vietnam) Co., Ltd.
Release : July 2026
"""

def season_risk_score(risk_level):
    scores = {
        "Low": 20,
        "Medium": 50,
        "High": 80,
    }
    return scores.get(risk_level, 50)


def trend_risk_score(trend):
    scores = {
        "Strong Falling": 15,
        "Falling": 25,
        "Stable": 40,
        "Rising": 65,
        "Strong Rising": 85,
    }
    return scores.get(trend, 40)


def market_gap_risk_score(market_gap_pct):
    if market_gap_pct >= 8:
        return 90
    elif market_gap_pct >= 4:
        return 70
    elif market_gap_pct <= -4:
        return 25
    else:
        return 45


def calculate_market_risk(market, trend, market_gap_pct=0):
    season_score = season_risk_score(market["Risk"])
    trend_score = trend_risk_score(trend)
    gap_score = market_gap_risk_score(market_gap_pct)

    total_score = (
        season_score * 0.40 +
        trend_score * 0.30 +
        gap_score * 0.30
    )

    if total_score >= 75:
        level = "HIGH"
    elif total_score >= 45:
        level = "MEDIUM"
    else:
        level = "LOW"

    return {
        "Score": round(total_score, 1),
        "Level": level,
        "Season Score": season_score,
        "Trend Score": trend_score,
        "Market Gap Score": gap_score,
    }