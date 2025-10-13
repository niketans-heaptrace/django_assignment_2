from django.urls import path
from .views import ProductBulkCreateView, ProductOrderView, CustomerProductsView, CustomerProductDeleteView

urlpatterns = [
    path('product', ProductBulkCreateView.as_view(), name='product-bulk-create'),
    path('product/order', ProductOrderView.as_view(), name='product-order'),
    path('customer/<int:customer_id>/products', CustomerProductsView.as_view(), name='customer-products'),
    path('customer/<int:customer_id>/product/<int:product_id>', CustomerProductDeleteView.as_view(), name='customer-product-delete'),
]
