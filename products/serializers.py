from rest_framework import serializers
from .models import Product
from .models import Order, OrderItem


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'name', 'description', 'price']


class ProductCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255)
    description = serializers.CharField(allow_blank=True)
    price = serializers.CharField(max_length=50)


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['name', 'description', 'price']


class OrderCreateSerializer(serializers.Serializer):
    Customer_id = serializers.IntegerField()
    Product_count = serializers.IntegerField()
    Products = OrderItemSerializer(many=True)

    def validate(self, data):
        products = data.get('Products', [])
        if len(products) != data.get('Product_count'):
            raise serializers.ValidationError('Product_count does not match number of Products')
        return data


class OrderResponseSerializer(serializers.Serializer):
    Customer_id = serializers.IntegerField()
    Message = serializers.CharField()
    product_count = serializers.IntegerField()
    Products = OrderItemSerializer(many=True)
