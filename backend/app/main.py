import csv
from datetime import date
from pathlib import Path
from threading import Lock

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

DATA = Path(__file__).resolve().parents[1] / "data" / "synthetic_transactions.csv"
LOCK = Lock()
app = FastAPI(title="FinPulse AI", description="Synthetic personal finance analysis prototype")

def read_rows():
    if not DATA.exists():
        raise HTTPException(503, "Dataset missing. Run python scripts/generate_dataset.py")
    with DATA.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

class Transaction(BaseModel):
    user_id: str = "demo_01"
    date: date
    description: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1, max_length=40)
    amount_inr: float = Field(gt=0, le=10_000_000)
    transaction_type: str = "expense"

@app.get("/health")
def health():
    return {"status": "ok", "dataset_ready": DATA.exists()}

@app.get("/transactions")
def transactions(user_id: str = "demo_01", limit: int = 100):
    rows = [r for r in read_rows() if r["user_id"] == user_id]
    return rows[-max(1, min(limit, 1000)):]

@app.post("/transactions", status_code=201)
def add_transaction(tx: Transaction):
    row = {**tx.model_dump(), "date": tx.date.isoformat(), "amount_inr": round(tx.amount_inr, 2), "is_synthetic_anomaly": "false"}
    with LOCK, DATA.open("a", encoding="utf-8", newline="") as f:
        csv.DictWriter(f, fieldnames=["user_id", "date", "description", "category", "amount_inr", "transaction_type", "is_synthetic_anomaly"]).writerow(row)
    return row

@app.get("/analysis/{user_id}")
def analysis(user_id: str):
    rows = [r for r in read_rows() if r["user_id"] == user_id and r["transaction_type"] == "expense"]
    if not rows:
        raise HTTPException(404, "No expenses found for this user")
    totals = {}
    for r in rows:
        totals[r["category"]] = totals.get(r["category"], 0) + float(r["amount_inr"])
    month = date.today().strftime("%Y-%m")
    current = sum(float(r["amount_inr"]) for r in rows if r["date"].startswith(month))
    daily = {}
    for r in rows:
        daily[r["date"]] = daily.get(r["date"], 0) + float(r["amount_inr"])
    avg = sum(daily.values()) / max(1, len(daily))
    tips = [f"{max(totals, key=totals.get)} is your largest recorded expense category; review it for possible savings."]
    if current:
        tips.append(f"You have spent ₹{current:,.0f} so far this month. Your recent daily average suggests roughly ₹{avg * 30:,.0f} per 30 days; this is a simple estimate, not a trained forecast.")
    return {"user_id": user_id, "expense_total_inr": round(sum(totals.values()), 2), "current_month_inr": round(current, 2), "category_totals_inr": {k: round(v, 2) for k, v in sorted(totals.items())}, "estimated_30_day_spend_inr": round(avg * 30, 2), "tips": tips}
