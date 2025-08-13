import os, sys
from pathlib import Path
import django
import pandas as pd

# Setup Django environment
project_root = Path(__file__).resolve().parent.parent  
sys.path.append(str(project_root))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "retail_analytics.settings")
django.setup()

# Configuration
EXPORT_DIR = Path("static/data_exports")
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

out_csv = EXPORT_DIR / "csvs/low_stock_report.csv"

from warehouse.models import DimProduct 

# === Parameters ===
LOW_STOCK_THRESHOLD = 30

# === Query Data ===
products = DimProduct.objects.filter(stock_quantity__lt=LOW_STOCK_THRESHOLD).values(
    "name", "stock_quantity"
)

df = pd.DataFrame.from_records(products)

# === Export CSV ===
df.to_csv(out_csv, index=False)

print(f"✅ Saved: {out_csv}")
