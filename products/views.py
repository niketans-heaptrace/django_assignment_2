from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from .serializers import ProductCreateSerializer, ProductSerializer, OrderCreateSerializer, OrderResponseSerializer, OrderItemSerializer
from .models import Product, Order, OrderItem


class ProductBulkCreateView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def post(self, request):
        # Expecting a list of product objects
        if not isinstance(request.data, list):
            return Response({'detail': 'Expected a list of products.'}, status=status.HTTP_400_BAD_REQUEST)

        created = []
        errors = []
        for idx, item in enumerate(request.data):
            serializer = ProductCreateSerializer(data=item)
            if serializer.is_valid():
                prod = Product.objects.create(**serializer.validated_data)
                created.append(prod)
            else:
                errors.append({'index': idx, 'errors': serializer.errors})

        if errors:
            return Response({'detail': 'Some items failed validation', 'errors': errors}, status=status.HTTP_400_BAD_REQUEST)

        out_ser = ProductSerializer(created, many=True)
        return Response({'Count': len(created), 'Products': out_ser.data}, status=status.HTTP_201_CREATED)


class ProductOrderView(APIView):
    # Allow authenticated users and admins to place orders
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = OrderCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        customer_id = data['Customer_id']
        products = data['Products']
        product_count = data['Product_count']

        # Create order
        order = Order.objects.create(customer_id=customer_id, product_count=product_count)

        created_items = []
        for item in products:
            oi = OrderItem.objects.create(order=order, name=item['name'], description=item.get('description', ''), price=item.get('price', ''))
            created_items.append(oi)

        out = {
            'Customer_id': customer_id,
            'Message': 'products added successfully',
            'product_count': product_count,
            'Products': OrderItemSerializer(created_items, many=True).data,
        }

        return Response(out, status=status.HTTP_201_CREATED)


class CustomerProductsView(APIView):
    # Admins or the customer themself can view customer products
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, customer_id):
        # allow only admin or the same customer id
        if not request.user.is_staff and request.user.id != customer_id:
            return Response({'detail': 'Not authorized'}, status=status.HTTP_403_FORBIDDEN)

        orders = Order.objects.filter(customer_id=customer_id)
        items = OrderItem.objects.filter(order__in=orders)
        out_ser = OrderItemSerializer(items, many=True)
        return Response({
            'customer_id': customer_id,
            'product_count': items.count(),
            'Products': out_ser.data,
        })


class CustomerProductDeleteView(APIView):
    # Admin-only: delete a single OrderItem (product snapshot) for a given customer
    permission_classes = [permissions.IsAdminUser]

    def delete(self, request, customer_id, product_id):
        # find the order item that belongs to an order for this customer
        try:
            item = OrderItem.objects.get(id=product_id, order__customer_id=customer_id)
        except OrderItem.DoesNotExist:
            return Response({'detail': 'Product not found for this customer'}, status=status.HTTP_404_NOT_FOUND)

        item.delete()
        return Response({'Customer_id': customer_id, 'message': 'Products successfully deleted for customer'})
