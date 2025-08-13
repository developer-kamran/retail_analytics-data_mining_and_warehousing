import os, sys
import django
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

project_root = Path(__file__).resolve().parent.parent  
sys.path.append(str(project_root))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "retail_analytics.settings")
django.setup()

from warehouse.models import FactSales  # has FKs: customer, product, date, product->category via dim tables

EXPORT_DIR = Path("static/data_exports")
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

out_cat_csv = EXPORT_DIR / "csvs/sales_by_category.csv"
out_cat_png = EXPORT_DIR / "images/sales_by_category.png"
out_month_csv = EXPORT_DIR / "csvs/sales_by_month.csv"
out_month_png = EXPORT_DIR / "images/sales_by_month.png"

# -------- Extract: denormalize from warehouse
qs = (
    FactSales.objects
    .select_related("product__category", "date")
    .values(
        "product__category__name",  # category
        "date__year", "date__month",
        "total_price", "quantity"
    )
)
df = pd.DataFrame(list(qs))
if df.empty:
    print("⚠️ No data in FactSales. Run 'python load_to_warehouse.py' first.")
    raise SystemExit(0)

# -------- Sales by Category
cat = (
    df.groupby("product__category__name", dropna=False)
      .agg(total_sales=("total_price", "sum"), total_qty=("quantity", "sum"))
      .reset_index()
      .rename(columns={"product__category__name": "Category"})
)
cat.to_csv(out_cat_csv, index=False)
print(f"✅ Saved: {out_cat_csv}")

# -------- Sales by Month (YYYY-MM)
df["year_month"] = df["date__year"].astype(str) + "-" + df["date__month"].astype(str).str.zfill(2)
mon = (
    df.groupby("year_month", dropna=False)
      .agg(total_sales=("total_price", "sum"), total_qty=("quantity", "sum"))
      .reset_index()
)
mon.to_csv(out_month_csv, index=False)
print(f"✅ Saved: {out_month_csv}")
