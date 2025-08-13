from django.db import models

# Create your models here.
class DimCustomer(models.Model):
    customer_id = models.IntegerField(primary_key=True)
    name = models.CharField(max_length=100)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)

class DimCategory(models.Model):
    category_id = models.IntegerField(primary_key=True)
    name = models.CharField(max_length=100)

class DimProduct(models.Model):
    product_id = models.IntegerField(primary_key=True)
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.ForeignKey(DimCategory, on_delete=models.CASCADE)
    stock_quantity = models.PositiveIntegerField(default=0)

class DimSupplier(models.Model):
    supplier_id = models.IntegerField(primary_key=True)
    name = models.CharField(max_length=100)
    contact = models.CharField(max_length=15)
    address = models.TextField()

class DimDate(models.Model):
    date_id = models.IntegerField(primary_key=True)  # YYYYMMDD
    date = models.DateField()
    day = models.IntegerField()
    month = models.IntegerField()
    year = models.IntegerField()
    quarter = models.IntegerField()

class FactSales(models.Model):
    sale_id = models.IntegerField(primary_key=True)
    date = models.ForeignKey(DimDate, on_delete=models.CASCADE)
    customer = models.ForeignKey(DimCustomer, on_delete=models.CASCADE, null=True)
    product = models.ForeignKey(DimProduct, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
