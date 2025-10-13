from django.urls import path
from .views import ProductBulkCreateView, ProductOrderView, CustomerProductsView

urlpatterns = [
    path('product', ProductBulkCreateView.as_view(), name='product-bulk-create'),
    path('product/order', ProductOrderView.as_view(), name='product-order'),
    path('customer/<int:customer_id>/products', CustomerProductsView.as_view(), name='customer-products'),
]
