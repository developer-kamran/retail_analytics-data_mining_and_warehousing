from django.db import models

# Create your models here.


# -------------------
# 1. Customer Model
# -------------------
class Customer(models.Model):
    name= models.CharField(max_length=100)
    email= models.EmailField(unique=True)
    phone= models.CharField(max_length=15)
    address= models.TextField()

    def __str__(self):
        return self.name


# -------------------
# 2. Category Model
# -------------------
class Category(models.Model):
    name= models.CharField(max_length=100)

    def __str__(self):
        return self.name


# -------------------
# 3. Product Model
# -------------------
class Product(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    stock_quantity = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.name


# -------------------
# 4. Supplier Model
# -------------------
class Supplier(models.Model):
    name = models.CharField(max_length=100)
    contact = models.CharField(max_length=15)
    address = models.TextField()

    def __str__(self):
        return self.name


# -------------------
# 5. Inventory Model (for stock entries)
# -------------------
class Inventory(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE)
    quantity_added = models.PositiveIntegerField()
    date = models.DateTimeField()

    def __str__(self):
        return f"{self.quantity_added} units of {self.product.name}"


# -------------------
# 6. Sale Model (customer purchases)
# -------------------
class Sale(models.Model):
    customer =  models.ForeignKey(Customer, on_delete=models.SET_NULL, null = True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateTimeField()

    def __str__(self):
        return f"{self.quantity} x {self.product.name} to {self.customer.name if self.customer else 'Walk-in'}"
    