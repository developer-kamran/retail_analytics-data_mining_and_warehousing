from django.shortcuts import render, redirect
from django.utils import timezone
from datetime import timedelta
from .forms import *
from .models import *


# ---------------------
# View: Record a Sale
# ---------------------
def record_sale(request):
    if request.method == 'POST':
        form = SaleForm(request.POST)
        if form.is_valid:
            sale = form.save(commit=False)
            product = sale.product

            # Reduce product stock
            if product.stock_quantity >= sale.quantity:
                product.stoct_quantity -=sale.quantity
                product.save()

                # Calculate total price
                sale.total_price = sale.quantity * product.price
                sale.save()
                return redirect('sale_success')
            else:
                form.add_error('quantity', 'Not enough stock.')
    else:
        form = SaleForm()

    products = Product.objects.all()
    customers = Customer.objects.all()
    return render(request, 'store/record_sale.html', {'form': form, 'products': products,
        'customers': customers})


# -------------------------
# View: Add Inventory
# -------------------------
def add_inventory(request):
    if request.method == 'POST':
        form = InventoryForm(request.POST)
        if form.is_valid():
            inventory = form.save()
            product = inventory.product


            product.stock_quantity += inventory.quantity_added
            product.save()

            return redirect('inventory_success')
    else:
        form = InventoryForm()

    products = Product.objects.all()
    suppliers = Supplier.objects.all()

    return render(request, 'store/add_inventory.html', {'form': form, 'products': products,
        'suppliers': suppliers})


# Success views
def success(request):
    return render(request, 'store/success.html')

def dashboard(request):
    # Calculate time periods
    now = timezone.now()
    last_month = now - timedelta(days=30)
    
    # Product stats
    total_products = Product.objects.count()
    
    # For product growth, we'll use a different approach since we don't have created_at
    # We'll count products that have been sold in the last month as "active" products
    recent_products = Product.objects.filter(sale__date__gte=last_month).distinct().count()
    product_growth = ((recent_products / total_products) * 100) if total_products else 0
    
    # Sales stats
    total_sales = sum(sale.total_price for sale in Sale.objects.all())
    last_month_sales = sum(sale.total_price for sale in Sale.objects.filter(date__gte=last_month, date__lte=now))
    sales_growth = ((last_month_sales / total_sales) * 100) if total_sales else 0
    
    # Low stock items (assuming threshold is 10)
    low_stock_items = Product.objects.filter(stock_quantity__lte=30).count()
    
    # Active suppliers
    active_suppliers = Supplier.objects.count()
    
    # Recent activities
    recent_activities = []
    
    # Add recent inventory additions
    for inv in Inventory.objects.order_by('-date')[:3]:
        recent_activities.append({
            'title': 'New inventory added',
            'description': f"{inv.quantity_added} units of {inv.product.name} added from {inv.supplier.name}",
            'time_ago': get_time_ago(inv.date),
            'color_class': 'bg-green-100',
            'icon_color': 'text-green-600',
            'icon_path': 'M12 6v6m0 0v6m0-6h6m-6 0H6'
        })
    
    # Add recent sales
    for sale in Sale.objects.order_by('-date')[:3]:
        customer_name = sale.customer.name if sale.customer else 'Walk-in customer'
        recent_activities.append({
            'title': 'Sale recorded',
            'description': f"{sale.quantity} x {sale.product.name} sold to {customer_name} - ${sale.total_price}",
            'time_ago': get_time_ago(sale.date),
            'color_class': 'bg-blue-100',
            'icon_color': 'text-blue-600',
            'icon_path': 'M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z'
        })
    
    # Add low stock alerts
    for product in Product.objects.filter(stock_quantity__lte=5)[:3]:
        recent_activities.append({
            'title': 'Low stock alert',
            'description': f"{product.name} running low - only {product.stock_quantity} units remaining",
            'time_ago': 'Today',
            'color_class': 'bg-yellow-100',
            'icon_color': 'text-yellow-600',
            'icon_path': 'M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z'
        })
    
    context = {
        'total_products': total_products,
        'product_growth': round(product_growth, 1),
        'total_sales': total_sales,
        'sales_growth': round(sales_growth, 1),
        'low_stock_items': low_stock_items,
        'active_suppliers': active_suppliers,
        'recent_activities': recent_activities[:5],  # Limit to 5 most recent
    }
    
    return render(request, 'store/dashboard.html', context)

def get_time_ago(date):
    now = timezone.now()
    diff = now - date
    
    if diff.days > 0:
        return f"{diff.days} day{'s' if diff.days > 1 else ''} ago"
    elif diff.seconds > 3600:
        hours = diff.seconds // 3600
        return f"{hours} hour{'s' if hours > 1 else ''} ago"
    elif diff.seconds > 60:
        minutes = diff.seconds // 60
        return f"{minutes} minute{'s' if minutes > 1 else ''} ago"
    else:
        return "Just now"