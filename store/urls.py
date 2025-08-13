from django.urls import path
from .views import *

urlpatterns = [
    path('', dashboard, name='dashboard'),
    path('record-sale/', record_sale, name='record_sale'),
    path('add-inventory/', add_inventory, name='add_inventory'),
    path('sale-success/', success, name='sale_success'),
    path('inventory-success/', success, name='inventory_success'),
]