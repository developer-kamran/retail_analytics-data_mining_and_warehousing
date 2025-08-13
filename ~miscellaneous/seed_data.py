import os
import django
import random
from faker import Faker
from django.utils import timezone
from datetime import timedelta

# Setup Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "retail_analytics.settings")  # Replace with your settings module
django.setup()

from store.models import Customer, Category, Product, Supplier, Inventory, Sale

fake = Faker()

def generate_products():
    categories_data = {
        "Electronics": [
            "iPhone 15 Pro", "Samsung Galaxy S23", "Sony WH-1000XM5 Headphones",
            "Apple MacBook Pro 14\"", "Dyson V15 Detect Vacuum", "Nintendo Switch OLED",
            "Sony 65\" 4K OLED TV", "Bose QuietComfort Earbuds", "GoPro HERO11 Black",
            "Amazon Echo Dot (5th Gen)"
        ],
        "Clothing": [
            "Nike Air Force 1 Shoes", "Levi's 501 Original Jeans", "North Face Jacket",
            "Adidas Ultraboost Running Shoes", "Ralph Lauren Polo Shirt",
            "Calvin Klein Underwear Pack", "Tommy Hilfiger T-Shirt",
            "Patagonia Fleece Jacket", "H&M Basic T-Shirts Pack", "Zara Blazer"
        ],
        "Home & Kitchen": [
            "Instant Pot Duo 7-in-1", "Ninja Air Fryer", "KitchenAid Stand Mixer",
            "Cuisinart Food Processor", "Lodge Cast Iron Skillet",
            "OXO Good Grips Can Opener", "Bodum French Press", "Pyrex Glass Mixing Bowls",
            "Rubbermaid Food Storage Containers", "YETI Rambler Tumbler"
        ],
        "Books": [
            "Atomic Habits by James Clear", "The Midnight Library by Matt Haig",
            "Where the Crawdads Sing by Delia Owens", "It Ends With Us by Colleen Hoover",
            "The Seven Husbands of Evelyn Hugo", "Educated by Tara Westover",
            "Project Hail Mary by Andy Weir", "The Silent Patient by Alex Michaelides",
            "Dune by Frank Herbert", "The Alchemist by Paulo Coelho"
        ],
        "Toys": [
            "LEGO Star Wars Millennium Falcon", "Nerf Elite 2.0 Eagle Point",
            "Barbie Dreamhouse", "Hot Wheels Super Ultimate Garage",
            "Play-Doh 10-Pack", "Monopoly Classic Board Game",
            "Baby Yoda Animatronic Toy", "Melissa & Doug Wooden Building Blocks",
            "LOL Surprise OMG Doll", "Pokemon Trading Card Game Battle Academy"
        ],
        "Beauty": [
            "Olaplex No. 3 Hair Perfector", "Dyson Supersonic Hair Dryer",
            "La Mer Moisturizing Cream", "Estée Lauder Advanced Night Repair",
            "Charlotte Tilbury Pillow Talk Lipstick", "NARS Radiant Creamy Concealer",
            "Drunk Elephant C-Firma Serum", "Anastasia Beverly Hills Brow Wiz",
            "Sol de Janeiro Brazilian Bum Bum Cream", "The Ordinary Niacinamide Serum"
        ],
        "Sports": [
            "YETI Tundra 45 Cooler", "Hydro Flask Water Bottle",
            "Nike Pro Training Shorts", "Adidas Soccer Ball",
            "Wilson Tennis Racket", "Callaway Golf Clubs Set",
            "Fitbit Charge 5", "Garmin Forerunner 255", "Under Armour Training Shoes",
            "Lululemon Yoga Mat"
        ],
        "Grocery": [
            "Kellogg's Frosted Flakes", "Coca-Cola 12-Pack",
            "Lay's Classic Potato Chips", "Ben & Jerry's Ice Cream",
            "Oreo Original Cookies", "Barilla Pasta", "Heinz Ketchup",
            "Campbell's Chicken Noodle Soup", "Quaker Oats", "Folgers Coffee"
        ]
    }

    products = []
    for category_name, product_names in categories_data.items():
        category, _ = Category.objects.get_or_create(name=category_name)
        
        for product_name in product_names:
            product = Product.objects.create(
                name=product_name,
                price=round(random.uniform(5, 500), 2),  # Realistic price range with 2 decimal places
                category=category,
                stock_quantity=random.randint(0, 200)
            )
            products.append(product)
    return products

def generate_fake_data():
    # Clear existing data (optional)
    Customer.objects.all().delete()
    Category.objects.all().delete()
    Product.objects.all().delete()
    Supplier.objects.all().delete()
    Inventory.objects.all().delete()
    Sale.objects.all().delete()

    # -------------------
    # 1. Generate Customers
    # -------------------
    customers = []
    for _ in range(20):
        customer = Customer(
            name=fake.name(),
            email=fake.email(),
            phone=fake.phone_number()[:15],
            address=fake.address()
        )
        customer.save()
        customers.append(customer)
    print(f"Created {len(customers)} customers")

    # -------------------
    # 2. Generate Suppliers
    # -------------------
    suppliers = []
    for _ in range(10):
        supplier = Supplier(
            name=fake.company(),
            contact=fake.phone_number()[:15],
            address=fake.address()
        )
        supplier.save()
        suppliers.append(supplier)
    print(f"Created {len(suppliers)} suppliers")

    # -------------------
    # 3. Generate Product Records
    # -------------------
    products = generate_products()
    print(f"Created {len(products)} products")

    # -------------------
    # 4. Generate Inventory Records
    # -------------------
    inventory_records = []
    for _ in range(100):
        # Generate a random date within the past year
        random_date = timezone.now() - timedelta(days=random.randint(1, 365))
        
        inventory = Inventory(
            product=random.choice(products),
            supplier=random.choice(suppliers),
            quantity_added=random.randint(1, 100),
            date=random_date
        )
        inventory.save()
        inventory_records.append(inventory)
    print(f"Created {len(inventory_records)} inventory records")

    # -------------------
    # 5. Generate Sales
    # -------------------
    sales = []
    for _ in range(200):
        product = random.choice(products)
        quantity = random.randint(1, 5)
        total_price = round(product.price * quantity, 2)
        
        # 20% chance of walk-in customer (no customer)
        customer = random.choice(customers) if random.random() > 0.2 else None
        
        # Generate a random date within the past year
        random_date = timezone.now() - timedelta(days=random.randint(1, 365))
        
        sale = Sale(
            customer=customer,
            product=product,
            quantity=quantity,
            total_price=total_price,
            date=random_date
        )
        sale.save()
        sales.append(sale)
    print(f"Created {len(sales)} sales")

if __name__ == "__main__":
    generate_fake_data()