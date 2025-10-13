from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name','last_name','email', 'password', 'is_staff']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        validated_data['password'] = make_password(validated_data['password'])
        return super(UserSerializer, self).create(validated_data)


class AdminUserSerializer(serializers.Serializer):
    Id = serializers.IntegerField(source='id')
    email = serializers.EmailField()
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    type = serializers.SerializerMethodField()

    def get_type(self, obj):
        return 'admin' if obj.is_staff else 'customer'


class AdminUserUpdateSerializer(serializers.Serializer):
    Id = serializers.IntegerField()
    email = serializers.EmailField()
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    type = serializers.ChoiceField(choices=['admin', 'customer'])

    def validate_Id(self, value):
        if not User.objects.filter(id=value).exists():
            raise serializers.ValidationError('User with this Id does not exist')
        return value