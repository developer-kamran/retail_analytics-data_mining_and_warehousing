import os, sys
import django
from pathlib import Path
import pandas as pd

project_root = Path(__file__).resolve().parent.parent  
sys.path.append(str(project_root))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "retail_analytics.settings")
django.setup()

from warehouse.models import FactSales

EXPORT_DIR = Path("static/data_exports")
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

out_csv = EXPORT_DIR / "csvs/top_5_customers.csv"
out_png = EXPORT_DIR / "images/top_5_customers.png"

# Extract
qs = FactSales.objects.select_related("customer").values(
    "customer__name", "total_price"
)
df = pd.DataFrame(list(qs))

if df.empty:
    print("⚠️ No sales data in warehouse. Run 'python load_to_warehouse.py' first.")
    raise SystemExit(0)

df["customer__name"] = df["customer__name"].fillna("Walk-in")

# Aggregate
customers = (
    df.groupby("customer__name", as_index=False)
      .agg(total_purchase=("total_price", "sum"))
      .sort_values("total_purchase", ascending=False)
      .head(5)
)

# Save CSV
customers.to_csv(out_csv, index=False)
print(f"✅ Saved: {out_csv}")
