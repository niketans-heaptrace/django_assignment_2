from django.shortcuts import render

from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import UserSerializer
from .pagination import SmallResultsSetPagination
from .serializers import AdminUserSerializer
from .serializers import AdminUserUpdateSerializer

# 1️⃣ Admin Creation API
class CreateAdminView(generics.CreateAPIView):
    serializer_class = UserSerializer

    def perform_create(self, serializer):
        serializer.save(is_staff=True, is_superuser=True)


# 2️⃣ Customer Signup API
class CustomerSignupView(generics.CreateAPIView):
    serializer_class = UserSerializer

    def perform_create(self, serializer):
        serializer.save(is_staff=False, is_superuser=False)


# 3️⃣ Login API
class LoginView(APIView):
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        user = authenticate(username=username, password=password)
        if user is not None:
            refresh = RefreshToken.for_user(user)
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'username': user.username,
                'is_admin': user.is_staff,
            })
        else:
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)


# 4️⃣ Paginated User List (admin only)
class UserListView(generics.ListAPIView):
    queryset = User.objects.all().order_by('id')
    serializer_class = UserSerializer
    pagination_class = SmallResultsSetPagination
    permission_classes = [permissions.IsAdminUser]


class AdminUserListView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        qs = User.objects.all().order_by('id')

        # filters
        user_type = request.query_params.get('type')  # expected 'admin' or 'customer'
        email = request.query_params.get('email')
        name = request.query_params.get('name')

        if user_type:
            if user_type.lower() == 'admin':
                qs = qs.filter(is_staff=True)
            elif user_type.lower() == 'customer':
                qs = qs.filter(is_staff=False)

        if email:
            qs = qs.filter(email__icontains=email)

        if name:
            qs = qs.filter(first_name__icontains=name) | qs.filter(last_name__icontains=name)

        # pagination
        paginator = SmallResultsSetPagination()
        page = paginator.paginate_queryset(qs, request)
        ser = AdminUserSerializer(page, many=True)
        return paginator.get_paginated_response({'Count': qs.count(), 'users': ser.data})


class AdminUserUpdateView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def put(self, request):
        serializer = AdminUserUpdateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        user = User.objects.get(id=data['Id'])
        user.email = data['email']
        user.first_name = data['first_name']
        user.last_name = data['last_name']
        user.is_staff = True if data['type'] == 'admin' else False
        user.save()

        out_ser = AdminUserSerializer(user)
        return Response(out_ser.data)