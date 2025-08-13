from django.urls import path
from .views import *

urlpatterns = [
    path("charts/", dashboard, name="charts"),

    # JSON APIs for charts
    path("api/monthly-sales/", api_monthly_sales, name="api_monthly_sales"),
    path("api/top-customers/", api_top_customers, name="api_top_customers"),
    path("api/sales-by-category/", api_sales_by_category, name="api_sales_by_category"),
    path('api/low-stock-alert/', api_low_stock_alert, name='low_stock_alert'),
    path('api/category-performance/', api_category_performance, name='api_category_performance'),
    path('api/category-trends/', api_category_trends, name='api_category_trends'),

]
