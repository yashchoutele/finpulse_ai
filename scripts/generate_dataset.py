import csv
import json
import random
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

SEED = 20261220
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "backend" / "data"
MERCHANTS = {
    "Food": [("Fresh Mart", 180, 1400), ("Cafe Corner", 120, 850), ("Daily Kitchen", 150, 1100)],
    "Transport": [("City Metro", 30, 250), ("Ride Share", 90, 600), ("Fuel Stop", 500, 1800)],
    "Shopping": [("Home Store", 250, 2600), ("Market Square", 180, 1800)],
    "Bills": [("Power Utility", 700, 2400), ("Internet Service", 600, 1200)],
    "Rent": [("Monthly Rent", 9000, 18000)],
    "Utilities": [("Water Works", 250, 900), ("Mobile Network", 300, 800)],
    "Entertainment": [("Cinema House", 250, 1100), ("Music Subscription", 99, 299)],
    "Healthcare": [("Health Clinic", 300, 1800), ("Care Pharmacy", 120, 900)],
    "Other": [("Local Shop", 100, 900)],
}

def main():
    rng = random.Random(SEED)
    end = date.today()
    start = end - timedelta(days=364)
    rows = []
    for user_num in range(1, 9):
        user = f"demo_{user_num:02d}"
        salary = rng.randint(38000, 85000)
        for day_offset in range(365):
            day = start + timedelta(days=day_offset)
            if day.day == 1:
                rows.append((user, day.isoformat(), "Monthly Salary", "Salary", salary, "income", False))
                cat, options = rng.choice(list(MERCHANTS.items())) if False else ("Rent", MERCHANTS["Rent"])
                rows.append((user, day.isoformat(), "Monthly Rent", cat, rng.randint(9000, 18000), "expense", False))
            if day.day == 5:
                rows.append((user, day.isoformat(), "Internet Service", "Bills", rng.randint(600, 1200), "expense", False))
            weights = [0.9, 0.45, 0.3, 0.12, 0.16, 0.08, 0.10, 0.08, 0.2]
            for cat, chance in zip(MERCHANTS, weights):
                if rng.random() < chance * (1.25 if day.weekday() >= 5 and cat in ("Food", "Shopping", "Entertainment") else 1):
                    merchant, low, high = rng.choice(MERCHANTS[cat])
                    amount = round(rng.uniform(low, high), 2)
                    rows.append((user, day.isoformat(), merchant, cat, amount, "expense", False))
        for _ in range(5):
            day = start + timedelta(days=rng.randrange(365))
            cat = rng.choice(["Shopping", "Healthcare", "Other"])
            merchant = rng.choice(MERCHANTS[cat])[0]
            rows.append((user, day.isoformat(), merchant, cat, round(rng.uniform(4500, 12000), 2), "expense", True))
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "synthetic_transactions.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["user_id", "date", "description", "category", "amount_inr", "transaction_type", "is_synthetic_anomaly"])
        writer.writerows(sorted(rows, key=lambda row: (row[0], row[1])))
    summary = {"seed": SEED, "records": len(rows), "users": 8, "date_start": start.isoformat(), "date_end": end.isoformat(), "categories": dict(Counter(r[3] for r in rows)), "labelled_anomalies": sum(r[6] for r in rows)}
    (OUT / "dataset_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
