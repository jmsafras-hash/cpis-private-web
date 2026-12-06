# CPIS v2.0 — Private Web Edition (migration preview)

Original system: Mohamed Safras, CPIS v1.0, July 2026.
This migration keeps the active v1.0 forecast, trend, risk, buying recommendation
and market analysis formulas. It does not introduce a new validated forecast model.

## Private deployment — Streamlit Community Cloud
1. Extract this ZIP; upload the contents (not the enclosing folder) to a NEW
   **Private** GitHub repository named `cpis-private-web`. Do not upload the original ZIP.
   Keep `.gitignore` and `requirements.txt` at repository root.
2. Open https://share.streamlit.io/ and connect the GitHub account; grant repository access.
3. Create an app, choose the private repository and branch `main`.
   Main file path: `Scripts/app.py`. Choose Python 3.12 in Advanced settings.
4. In app settings, verify access is private and invite only approved email addresses.
   Check the URL while signed out in a separate private browsing window.
   Community Cloud permits one private app at a time.
5. Start with Synthetic demo. Verify charts, inputs and Excel download.
   Never upload real data without employer approval for this cloud service.
   Private access is a hosting-platform setting, not a password implemented in the app.
   Community Cloud documentation: https://docs.streamlit.io/deploy/streamlit-community-cloud/share-your-app

## Run locally (optional)
Use Python 3.12:
```
python -m venv .venv
```
Activate the environment (`.venv\\Scripts\\activate` on Windows;
`source .venv/bin/activate` on macOS/Linux), then:
```
python -m pip install -r requirements.txt
python -m streamlit run Scripts/app.py
```

## Data
Select Upload workbook and choose your original Data/cassia_prices.xlsx locally.
Required sheets:
- Purchase_Data: Purchase Date, Supplier, Commodity, Grade, Quantity, Unit Price
- Market_Calendar: Month, Season, Expected_Direction, Risk_Level, Advice
  (months 1–12, risk values Low/Medium/High).
Prices must be VND/kg and quantities kg. No automatic conversions.
Supplier_Quotes is not read by the original active dashboard or this migration.
No actual workbook, supplier names, generated reports or Windows binaries are bundled.
Do not add them to GitHub (the ignore file is only a safeguard, not access control).
Uploads are processed in server memory, not stored in a shared database;
upload again when starting a new session. The hosting provider still processes
the data; use real data only with employer approval. Reports are returned from memory.
Do not publish the app or share reports outside authorized users.

## Model limitations and checks
The original active forecasting engine extrapolates recent monthly changes and
a manually entered current price gap. Forecasts are not automatically updated
from live quotes and do not have validated prediction intervals.
Grade, supplier and date filters affect the calculations. Use a comparable grade
and relevant date range; do not interpret blended grades as a single market price.
The current price is initialized from filtered historical data, not a live quote.
The risk score is a rule-based indicator, not a probability.
The demo uses entirely artificial data and a generic calendar.
Data management, live weather, supplier quote module, shipment coverage, database,
role-based access and formal model validation are not part of this migration preview.

## Verification
Run `python -m unittest discover -s tests -v` after installing requirements.
Check the browser app and authentication on the actual deployment before use.
