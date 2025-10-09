from django.urls import path
from .views import CreateAdminView, CustomerSignupView, LoginView
from .views import UserListView

urlpatterns = [
    path('admin/create/', CreateAdminView.as_view(), name='create-admin'),
    path('signup/', CustomerSignupView.as_view(), name='customer-signup'),
    path('login/', LoginView.as_view(), name='login'),
    path('users/', UserListView.as_view(), name='user-list'),
]