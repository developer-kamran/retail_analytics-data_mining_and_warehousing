from django.contrib import admin
from .models import *

# Register your models here.

admin.site.register(DimCustomer)
admin.site.register(DimCategory)
admin.site.register(DimProduct)
admin.site.register(DimSupplier)
admin.site.register(DimDate)
admin.site.register(FactSales)
