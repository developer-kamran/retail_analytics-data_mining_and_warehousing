from django.contrib import admin
from .models import Customer, Product, Category, Inventory,  Sale, Supplier

# Register your models here.

admin.site.register(Customer)
admin.site.register(Product)
admin.site.register(Category)
admin.site.register(Supplier)
admin.site.register(Inventory)
admin.site.register(Sale)