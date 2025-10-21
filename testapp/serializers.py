from rest_framework import serializers
from django.contrib.auth.models import User
from .models import UserProfile, VendorProfile, Product, ShoppingCart, CartItem, Order, Review, DiscountCode

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user

class UserProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer()
    class Meta:
        model = UserProfile
        fields = ['user', 'shipping_address', 'billing_address']

    def create(self, validated_data):
        user_data = validated_data.pop('user')
        user = UserSerializer().create(user_data)
        profile = UserProfile.objects.create(user=user, **validated_data)
        return profile

class VendorProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer()
    class Meta:
        model = VendorProfile
        fields = ['user', 'store_name']

    def create(self, validated_data):
        user_data = validated_data.pop('user')
        user = UserSerializer().create(user_data)
        profile = VendorProfile.objects.create(user=user, **validated_data)
        return profile

class ProductSerializer(serializers.ModelSerializer):
    vendor = serializers.PrimaryKeyRelatedField(queryset=User.objects.filter(vendorprofile__isnull=False), write_only=True)
    class Meta:
        model = Product
        fields = ['product_id', 'name', 'description', 'price', 'stock_level', 'image_urls', 'vendor']

class ShoppingCartSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    class Meta:
        model = ShoppingCart
        fields = ['cart_id', 'user', 'total_amount']
        read_only_fields = ['total_amount']

class CartItemSerializer(serializers.ModelSerializer):
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all())
    class Meta:
        model = CartItem
        fields = ['cart_item_id', 'product', 'quantity', 'unit_price']

class OrderSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    class Meta:
        model = Order
        fields = ['order_id', 'user', 'order_date', 'total_amount', 'billing_info', 'shipping_info', 'status', 'payment_transaction_id']
        read_only_fields = ['order_date']

class ReviewSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all())

    class Meta:
        model = Review
        fields = ['review_id', 'product', 'user', 'rating', 'comment', 'review_date', 'status']
        read_only_fields = ['review_date']

class DiscountCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiscountCode
        fields = ['code', 'discount_percentage', 'is_active']