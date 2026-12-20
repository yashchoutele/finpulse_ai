# FinPulse AI

A practical, local-first prototype for exploring personal spending. It uses reproducible synthetic data and provides a FastAPI backend plus a Streamlit dashboard. All amounts are INR. The demo is not financial advice.

## Quick start (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts\generate_dataset.py
uvicorn backend.app.main:app --reload
```

In another terminal, activate the environment and run `streamlit run frontend\app.py`. The API docs are at http://127.0.0.1:8000/docs. The generated demo CSV is `backend/data/synthetic_transactions.csv`.

## Dataset

The seeded generator creates 12 months of transactions for 8 synthetic users with recurring bills, varied daily expenses, income, and labelled unusual expenses. It writes a CSV and a reproducibility summary. The UI and API read that local CSV; no bank connection or credentials are used.

## Project structure

```text
backend/app/       FastAPI routes and analysis services
backend/data/      Generated synthetic demo data
frontend/          Streamlit interactive prototype
scripts/           Reproducible data generator
```

## Scope

The prototype supports transaction listing/creation, category totals, simple recent-history spending estimates, labelled anomaly examples, and personalized rule-based tips. It intentionally avoids claiming trained ML performance. Forecasting and anomaly metrics need a larger held-out evaluation before model claims are appropriate.

## Privacy

Use synthetic, anonymized, or explicitly consented data only. Do not commit real financial information. The CSV in this repository is synthetic.
