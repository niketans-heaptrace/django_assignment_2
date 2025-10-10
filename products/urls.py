from django.urls import path
from .views import ProductBulkCreateView, ProductOrderView

urlpatterns = [
    path('product', ProductBulkCreateView.as_view(), name='product-bulk-create'),
    path('product/order', ProductOrderView.as_view(), name='product-order'),
]
