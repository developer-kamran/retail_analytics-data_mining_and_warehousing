import os
import sys
from pathlib import Path
import pandas as pd
import django

# Django setup
project_root = Path(__file__).resolve().parent.parent
sys.path.append(str(project_root))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "retail_analytics.settings")
django.setup()

from warehouse.models import FactSales

# Configuration
EXPORT_DIR = Path("static/data_exports")
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

def get_data():
    """Extract and clean data from database"""
    qs = FactSales.objects.select_related("product__category", "date").values(
        "product__category__name", "date__year", "date__month", "total_price"
    )
    df = pd.DataFrame(list(qs))
    
    if df.empty:
        print("⚠️ No sales data in warehouse.")
        return None
    
    # Clean and transform data
    df["product__category__name"] = df["product__category__name"].fillna("Unknown")
    df["month"] = pd.to_datetime(
        df["date__year"].astype(str) + "-" + df["date__month"].astype(str) + "-01"
    )
    
    # Aggregate monthly sales per category
    monthly_sales = (
        df.groupby(["month", "product__category__name"], as_index=False)
        .agg(total_sales=("total_price", "sum"))
        .sort_values(["month", "product__category__name"])
    )
    
    # Convert to numeric and clean
    monthly_sales['total_sales'] = pd.to_numeric(monthly_sales['total_sales'], errors='coerce')
    monthly_sales = monthly_sales.dropna(subset=['total_sales'])
    
    return monthly_sales


def main():
    try:
        # Get data
        monthly_sales = get_data()
        if monthly_sales is None:
            return
        
        # Save the cleaned data
        out_csv = EXPORT_DIR / "csvs/category_performance_over_time.csv"
        monthly_sales.to_csv(out_csv, index=False)
        print(f"✅ Saved: {out_csv}")
                
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        raise

if __name__ == "__main__":
    main()