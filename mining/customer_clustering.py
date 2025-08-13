import os, sys
import django
from pathlib import Path
import pandas as pd
from sklearn.cluster import KMeans

project_root = Path(__file__).resolve().parent.parent  
sys.path.append(str(project_root))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "retail_analytics.settings")
django.setup()

from warehouse.models import FactSales

EXPORT_DIR = Path("static/data_exports")
EXPORT_DIR.mkdir(parents=True, exist_ok=True)
out_csv = EXPORT_DIR / "csvs/customer_clusters.csv"
out_png = EXPORT_DIR / "images/customer_clusters.png"

# Extract from warehouse (denormalized in-memory)
rows = (
    FactSales.objects
    .select_related("customer", "product", "date")
    .values(
        "customer__name",
        "customer__email",
        "total_price",
        "date__year",
        "date__month",
        "date__day",
    )
)

df = pd.DataFrame(list(rows))

if df.empty:
    print("⚠️ No data in FactSales. Run 'python load_to_warehouse.py' after you have Sales.")
    raise SystemExit(0)

# Fill null customer names as 'Walk-in' and emails as ''
df["customer__name"] = df["customer__name"].fillna("Walk-in")
df["customer__email"] = df["customer__email"].fillna("")

# Transform: total purchase by customer 
customer_totals = (
    df.groupby(["customer__name", "customer__email"], dropna=False)["total_price"]
      .sum()
      .reset_index()
      .rename(columns={
          "customer__name": "Customer",
          "customer__email": "Email",
          "total_price": "TotalPurchase"
      })
)

#  Mining: KMeans on TotalPurchase 
#  Guard for too-few rows vs clusters
k = 3
n_samples = len(customer_totals)
if n_samples < k:
    k = max(1, n_samples)  # fall back to 1..n
X = customer_totals[["TotalPurchase"]].values
kmeans = KMeans(n_clusters=k, random_state=42, n_init="auto")
customer_totals["Cluster"] = kmeans.fit_predict(X)

# Output CSV
customer_totals.to_csv(out_csv, index=False)
print(f"✅ Saved: {out_csv}")

