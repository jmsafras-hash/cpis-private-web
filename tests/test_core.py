import sys
from pathlib import Path
from io import BytesIO
import unittest
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Scripts"))
from data_loader import demo_data, validate, load_workbook
from market_analysis import monthly_market, monthly_market_by_grade, grade_summary, supplier_summary
from forecast_engine import generate_forecast
from recommendation import price_trend, buying_recommendation
from seasonality import get_market_information
from risk_engine import calculate_market_risk
from dashboard import export_excel_report

class CoreTests(unittest.TestCase):
    def test_demo_pipeline(self):
        df, cal = demo_data()
        monthly = monthly_market(df)
        self.assertEqual(len(df), 60)
        self.assertEqual(len(monthly), 30)
        price = 80000
        f = generate_forecast(monthly, price)
        trend, _, pct = price_trend(monthly, price)
        market = get_market_information(cal, 7)
        rec, reason, _ = buying_recommendation(price, f, market, trend)
        risk = calculate_market_risk(market, trend, f["Market Gap %"])
        self.assertTrue(0 <= risk["Score"] <= 100)
        report = export_excel_report(grade_summary(df), supplier_summary(df), monthly,
                monthly_market_by_grade(df), market, price, f, rec, reason, trend, pct, risk)
        with pd.ExcelFile(BytesIO(report)) as x:
            self.assertIn("Executive Summary", x.sheet_names)
            self.assertIn("Supplier Summary", x.sheet_names)

    def test_workbook_upload(self):
        df, cal = demo_data()
        buf = BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            df.to_excel(writer, sheet_name="Purchase_Data", index=False)
            cal.to_excel(writer, sheet_name="Market_Calendar", index=False)
        buf.seek(0)
        loaded, _ = load_workbook(buf)
        self.assertEqual(len(loaded), len(df))

    def test_invalid_price(self):
        df, cal = demo_data()
        df.loc[0, "Unit Price"] = 0
        with self.assertRaises(ValueError):
            validate(df, cal)

    def test_invalid_calendar(self):
        df, cal = demo_data()
        with self.assertRaises(ValueError):
            validate(df, cal.iloc[:-1])
