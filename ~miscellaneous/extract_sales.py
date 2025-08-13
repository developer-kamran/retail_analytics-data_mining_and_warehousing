import os
import django
import pandas as pd
from pathlib import Path

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'retail_analytics.settings')
django.setup()

from store.models import Sale

# Define export directory
EXPORT_DIR = Path("data_exports")
EXPORT_DIR.mkdir(parents=True, exist_ok=True)
csv_path = EXPORT_DIR / "sales_data.csv"

# Extract Sales Data
sales = Sale.objects.select_related('product', 'customer')

# Transform into pandas DataFrame
data = []
for sale in sales:
    data.append({
        'Customer': sale.customer if sale.customer else 'Walk-in',
        'Product': sale.product.name,
        'Price': float(sale.product.price),
        'Quantity': sale.quantity,
        'Total': float(sale.total_price),
        'Date': sale.date.strftime('%Y-%m-%d'),
    })

df = pd.DataFrame(data)
df.to_csv(csv_path, index=False)

print(f"✅ Exported sales data to '{csv_path}'")
