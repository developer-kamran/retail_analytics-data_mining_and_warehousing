from django.http import JsonResponse
from django.shortcuts import render
from django.db.models import Sum, F, Q
from django.db.models.functions import ExtractYear, ExtractMonth
from datetime import datetime
import numpy as np
from .models import *

def dashboard(request):
    return render(request, "warehouse/charts.html")

# APIs (JSON)

def api_monthly_sales(request):
    current_date = datetime.now()
    current_year = current_date.year
    current_month = current_date.month
    
    qs = (FactSales.objects
          .filter(
              Q(date__year__lt=current_year) |  # Years before current year
              Q(date__year=current_year, date__month__lt=current_month)  # Current year but months before current month
          )
          .select_related("date")
          .values(year=F("date__year"), month=F("date__month"))
          .annotate(total_sales=Sum("total_price"))
          .order_by("year", "month"))
    
    labels = [f"{r['year']}-{str(r['month']).zfill(2)}" for r in qs]
    values = [float(r["total_sales"]) for r in qs]
    return JsonResponse({"labels": labels, "values": values})

def api_top_customers(request):
    qs = (FactSales.objects
          .select_related("customer")
          .values(name=F("customer__name"))
          .annotate(total_purchase=Sum("total_price"))
          .order_by("-total_purchase")[:5])
    labels = [r["name"] or "Walk-in" for r in qs]
    values = [float(r["total_purchase"]) for r in qs]
    return JsonResponse({"labels": labels, "values": values})

def api_sales_by_category(request):
    qs = (FactSales.objects
          .select_related("product__category")
          .values(cat=F("product__category__name"))
          .annotate(total_sales=Sum("total_price"))
          .order_by("-total_sales"))
    labels = [r["cat"] or "Uncategorized" for r in qs]
    values = [float(r["total_sales"]) for r in qs]
    return JsonResponse({"labels": labels, "values": values})

def api_low_stock_alert(request):
    LOW_STOCK_THRESHOLD = 30
    
    low_stock_products = (DimProduct.objects
                         .filter(stock_quantity__lt=LOW_STOCK_THRESHOLD)
                         .values("name", "stock_quantity")
                         .order_by("stock_quantity"))
    
    products = list(low_stock_products)
    
    labels = [p["name"] for p in products]
    values = [p["stock_quantity"] for p in products]
    
    return JsonResponse({
        "labels": labels,
        "values": values,
        "threshold": LOW_STOCK_THRESHOLD
    })

def api_category_performance(request):
    qs = (FactSales.objects
          .select_related("product__category", "date")
          .values(category=F("product__category__name"), 
                 year=F("date__year"), 
                 month=F("date__month"))
          .annotate(total_sales=Sum("total_price"))
          .order_by("year", "month"))
    
    if not qs.exists():
        return JsonResponse({"error": "No sales data available"}, status=404)
    
    # Process data for stacked area chart
    categories = set()
    monthly_data = {}
    
    for entry in qs:
        month_key = f"{entry['year']}-{str(entry['month']).zfill(2)}"
        category = entry['category'] or "Uncategorized"
        categories.add(category)
        
        if month_key not in monthly_data:
            monthly_data[month_key] = {}
        monthly_data[month_key][category] = float(entry['total_sales'])
    
    # Prepare data for Chart.js
    labels = sorted(monthly_data.keys())
    categories = sorted(categories)
    
    datasets = []
    for category in categories:
        data = []
        for month in labels:
            data.append(monthly_data[month].get(category, 0))
        datasets.append({
            "label": category,
            "data": data,
            "backgroundColor": f"rgba({np.random.randint(0, 255)}, {np.random.randint(0, 255)}, {np.random.randint(0, 255)}, 0.6)"
        })
    
    return JsonResponse({
        "labels": labels,
        "datasets": datasets
    })

def api_category_trends(request):
    # Get individual category trends
    qs = (FactSales.objects
          .select_related("product__category", "date")
          .values(category=F("product__category__name"), 
                 year=F("date__year"), 
                 month=F("date__month"))
          .annotate(total_sales=Sum("total_price"))
          .order_by("category", "year", "month"))
    
    if not qs.exists():
        return JsonResponse({"error": "No sales data available"}, status=404)
    
    # Process data for small multiples
    category_data = {}
    for entry in qs:
        category = entry['category'] or "Uncategorized"
        month_key = f"{entry['year']}-{str(entry['month']).zfill(2)}"
        
        if category not in category_data:
            category_data[category] = {"labels": [], "data": []}
        
        category_data[category]["labels"].append(month_key)
        category_data[category]["data"].append(float(entry['total_sales']))
    
    return JsonResponse(category_data)