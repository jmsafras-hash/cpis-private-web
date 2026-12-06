"""Read a session-uploaded workbook; no server-side purchase data files."""
import pandas as pd
import numpy as np

PURCHASE_COLUMNS = ["Purchase Date", "Supplier", "Commodity", "Grade", "Quantity", "Unit Price"]
CALENDAR_COLUMNS = ["Month", "Season", "Expected_Direction", "Risk_Level", "Advice"]

def validate(df, calendar):
    missing = set(PURCHASE_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError("Missing Purchase_Data columns: " + ", ".join(sorted(missing)))
    missing = set(CALENDAR_COLUMNS) - set(calendar.columns)
    if missing:
        raise ValueError("Missing Market_Calendar columns: " + ", ".join(sorted(missing)))
    df = df[PURCHASE_COLUMNS].copy()
    df["Purchase Date"] = pd.to_datetime(df["Purchase Date"], errors="coerce")
    for col in ["Quantity", "Unit Price"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    for col in ["Supplier", "Commodity", "Grade"]:
        df[col] = df[col].astype("string").str.strip().replace("", pd.NA)
    valid = df.notna().all(axis=1) & np.isfinite(df["Quantity"]) & np.isfinite(df["Unit Price"]) & (df["Quantity"] > 0) & (df["Unit Price"] > 0)
    if not valid.all():
        raise ValueError(f"{int((~valid).sum())} invalid purchase rows. Correct missing or non-positive values before uploading.")
    if df.empty:
        raise ValueError("Purchase_Data is empty.")
    df["Value"] = df["Quantity"] * df["Unit Price"]
    df["Year"] = df["Purchase Date"].dt.year
    df["Month"] = df["Purchase Date"].dt.month
    df["Month Name"] = df["Purchase Date"].dt.strftime("%b")
    calendar = calendar[CALENDAR_COLUMNS].copy()
    calendar["Month"] = pd.to_numeric(calendar["Month"], errors="coerce")
    if len(calendar) != 12 or set(calendar["Month"]) != set(range(1,13)):
        raise ValueError("Market_Calendar must contain exactly one row for each month 1–12.")
    for col in CALENDAR_COLUMNS[1:]:
        calendar[col] = calendar[col].astype("string").str.strip().replace("", pd.NA)
    if calendar.isna().any().any() or not calendar["Risk_Level"].isin(["Low","Medium","High"]).all():
        raise ValueError("Market_Calendar has missing values or an invalid Risk_Level (use Low, Medium, High).")
    return df, calendar

def load_workbook(file):
    with pd.ExcelFile(file, engine="openpyxl") as book:
        df = pd.read_excel(book, sheet_name="Purchase_Data")
        calendar = pd.read_excel(book, sheet_name="Market_Calendar")
    return validate(df, calendar)

def demo_data():
    """Artificial values and generic calendar; not historical company records."""
    dates = pd.date_range("2024-01-01", periods=30, freq="MS")
    rows = []
    for i, date in enumerate(dates):
        for j, (supplier, grade) in enumerate([("Demo Supplier A","Demo Grade A"),("Demo Supplier B","Demo Grade B")]):
            rows.append([date + pd.Timedelta(days=4+j),supplier,"Cassia",grade,
                         1000+100*((i+j)%7),76000+int(3500*np.sin(i*0.6))+i*160+j*1200])
    calendar = pd.DataFrame([[m,"Illustrative season","Unspecified","Medium",
                              "Demo only; use an approved market calendar for real decisions."] for m in range(1,13)],columns=CALENDAR_COLUMNS)
    return validate(pd.DataFrame(rows,columns=PURCHASE_COLUMNS),calendar)
