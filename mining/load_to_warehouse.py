import os, sys
from pathlib import Path
import django
from datetime import date

project_root = Path(__file__).resolve().parent.parent  
sys.path.append(str(project_root))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'retail_analytics.settings')
django.setup()

from store.models import Customer, Category, Product, Supplier, Sale
from warehouse.models import DimCustomer, DimCategory, DimProduct, DimSupplier, DimDate, FactSales

def get_date_id(d):
    return int(d.strftime("%Y%m%d"))

def load_dimensions():
    # Customers
    for c in Customer.objects.all():
        DimCustomer.objects.update_or_create(
            customer_id=c.id,
            defaults={
                "name": c.name,
                "email": c.email,
                "phone": c.phone,
                "address": c.address
            }
        )
    # Categories
    for cat in Category.objects.all():
        DimCategory.objects.update_or_create(
            category_id=cat.id,
            defaults={"name": cat.name}
        )
    # Products
    for p in Product.objects.all():
        DimProduct.objects.update_or_create(
            product_id=p.id,
            defaults={
                "name": p.name,
                "price": p.price,
                "category_id": p.category.id,
                "stock_quantity": p.stock_quantity
            }
        )
    # Suppliers
    for s in Supplier.objects.all():
        DimSupplier.objects.update_or_create(
            supplier_id=s.id,
            defaults={
                "name": s.name,
                "contact": s.contact,
                "address": s.address
            }
        )

def load_fact_sales():
    for sale in Sale.objects.select_related("product", "customer"):
        # Date Dimension
        date_id = get_date_id(sale.date)
        DimDate.objects.update_or_create(
            date_id=date_id,
            defaults={
                "date": sale.date,
                "day": sale.date.day,
                "month": sale.date.month,
                "year": sale.date.year,
                "quarter": (sale.date.month - 1) // 3 + 1
            }
        )

        # Fact table
        FactSales.objects.update_or_create(
            sale_id=sale.id,
            defaults={
                "date_id": date_id,
                "customer_id": sale.customer.id if sale.customer else None,
                "product_id": sale.product.id,
                "quantity": sale.quantity,
                "unit_price": sale.product.price,
                "total_price": sale.total_price
            }
        )

if __name__ == "__main__":
    print("📥 Loading Dimensions...")
    load_dimensions()
    print("✅ Dimensions Loaded.")

    print("📥 Loading Fact Sales...")
    load_fact_sales()
    print("✅ Fact Sales Loaded.")
