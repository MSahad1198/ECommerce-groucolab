# adminpanel/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.admin_login, name="admin_login"),
    path('dashboard/', views.admin_dashboard, name="admin_dashboard"),
    path('logout/', views.admin_logout, name="admin_logout"),
    path('products/', views.manage_products, name='manage_products'),
    path('products/add/', views.add_product, name='add_product'),
    path('products/<int:pk>/edit/', views.edit_product, name='edit_product'),
    path('products/<int:pk>/delete/', views.delete_product, name='delete_product'),
    # Customers
    path('customers/', views.manage_customers, name='manage_customers'),
    path('customers/<int:customer_id>/orders/', views.customer_orders, name='customer_orders'),  # customer orders
    path('sales-overview/', views.sales_overview, name='sales_overview'),  # sales overview
    
]
