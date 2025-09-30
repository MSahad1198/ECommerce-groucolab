from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.decorators import user_passes_test
from .models import AdminUser
from django.views.decorators.csrf import csrf_protect
from django.shortcuts import render, redirect, get_object_or_404
from homepage.models import Product
from .forms import ProductForm
from django.urls import reverse_lazy
from homepage.models import Customer, Order, OrderItem
from django.db.models import Sum, F
from django.utils import timezone
from datetime import timedelta
from homepage.models import OrderItem

def admin_login(request):
    if request.user.is_authenticated and isinstance(request.user, AdminUser):
        return redirect("admin_dashboard")   # Already logged in → skip login

    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        # Use custom backend explicitly
        user = authenticate(
            request,
            email=email,
            password=password,
            backend='adminpanel.backends.AdminBackend'
        )

        if user is not None and isinstance(user, AdminUser):
            login(request, user, backend='adminpanel.backends.AdminBackend')
            return redirect("admin_dashboard")
        else:
            messages.error(request, "Invalid admin credentials")

    return render(request, "adminpanel/loginAdmin.html")


def is_admin(user):
    return isinstance(user, AdminUser)


def admin_dashboard(request):
    return render(request, "adminpanel/dashboard.html")

def admin_logout(request):
    logout(request)
    return redirect("admin_login")   # Always send back to admin login

# ✅ Only allow superusers/staff
def admin_required(view_func):
    return user_passes_test(
        lambda u: isinstance(u, AdminUser) and u.is_superuser,
        login_url=reverse_lazy('admin_login')
    )(view_func)


@admin_required
def manage_products(request):
    products = Product.objects.all()
    return render(request, 'adminpanel/manage_products.html', {'products': products})

@admin_required
def add_product(request):
    if request.method == "POST":
        form = ProductForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('manage_products')
    else:
        form = ProductForm()
    return render(request, 'adminpanel/product_form.html', {'form': form, 'title': 'Add Product'})

@admin_required
def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            return redirect('manage_products')
    else:
        form = ProductForm(instance=product)
    return render(request, 'adminpanel/product_form.html', {'form': form, 'title': 'Edit Product'})

@admin_required
def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        product.delete()
        return redirect('manage_products')
    return render(request, 'adminpanel/confirm_delete.html', {'product': product})

@admin_required
def manage_customers(request):
    query = request.GET.get("q", "")
    customers = Customer.objects.all()

    if query:
        customers = customers.filter(username__icontains=query) | customers.filter(email__icontains=query)

    return render(
        request,
        "adminpanel/manage_customers.html",
        {"customers": customers, "query": query},
    )

@admin_required
def manage_customers(request):
    query = request.GET.get("q", "")
    customers = Customer.objects.all()

    if query:
        customers = customers.filter(username__icontains=query) | customers.filter(email__icontains=query)

    return render(
        request,
        "adminpanel/manage_customers.html",
        {"customers": customers, "query": query},
    )


@admin_required
def customer_orders(request, customer_id):
    customer = get_object_or_404(Customer, id=customer_id)
    orders = Order.objects.filter(user=customer).order_by("-created_at")
    return render(
        request,
        "adminpanel/customer_orders.html",
        {"customer": customer, "orders": orders},
    )

@admin_required
def sales_overview(request):
    today = timezone.now().date()
    start_week = today - timedelta(days=today.weekday())   # Monday
    start_month = today.replace(day=1)

    # Daily Sales
    daily_sales = (
        OrderItem.objects.filter(order__created_at__date=today)
        .values("product__name")
        .annotate(total_qty=Sum("quantity"), total_sales=Sum(F("quantity") * F("price")))
    )
    daily_total = sum(item["total_sales"] for item in daily_sales) or 0
    for item in daily_sales:
        item["percentage"] = (item["total_sales"] / daily_total * 100) if daily_total > 0 else 0

    # Weekly Sales
    weekly_sales = (
        OrderItem.objects.filter(order__created_at__date__gte=start_week)
        .values("product__name")
        .annotate(total_qty=Sum("quantity"), total_sales=Sum(F("quantity") * F("price")))
    )
    weekly_total = sum(item["total_sales"] for item in weekly_sales) or 0
    for item in weekly_sales:
        item["percentage"] = (item["total_sales"] / weekly_total * 100) if weekly_total > 0 else 0

    # Monthly Sales
    monthly_sales = (
        OrderItem.objects.filter(order__created_at__date__gte=start_month)
        .values("product__name")
        .annotate(total_qty=Sum("quantity"), total_sales=Sum(F("quantity") * F("price")))
    )
    monthly_total = sum(item["total_sales"] for item in monthly_sales) or 0
    for item in monthly_sales:
        item["percentage"] = (item["total_sales"] / monthly_total * 100) if monthly_total > 0 else 0

    return render(
        request,
        "adminpanel/sales_overview.html",
        {
            "daily_sales": daily_sales,
            "daily_total": daily_total,
            "weekly_sales": weekly_sales,
            "weekly_total": weekly_total,
            "monthly_sales": monthly_sales,
            "monthly_total": monthly_total,
        },
    )
