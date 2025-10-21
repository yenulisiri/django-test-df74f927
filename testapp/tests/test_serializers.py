from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import UserProfile, VendorProfile, Product, ShoppingCart, CartItem, Order, Review, DiscountCode
from testapp.serializers import UserSerializer, UserProfileSerializer, VendorProfileSerializer, ProductSerializer, ShoppingCartSerializer, CartItemSerializer, OrderSerializer, ReviewSerializer, DiscountCodeSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.vendor_user = User.objects.create_user(
            username='vendoruser',
            email='vendor@example.com',
            password='vendorpass123'
        )
        self.vendor_profile = VendorProfile.objects.create(user=self.vendor_user, store_name="Test Store")

        self.product = Product.objects.create(
            name='Test Product',
            description='This is a test product.',
            price=25.00,
            stock_level=100,
            vendor=self.vendor_user
        )

    def test_user_serializer_valid_data(self):
        data = {'username': 'newuser', 'email': 'new@example.com', 'password': 'newpass123'}
        serializer = UserSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        user = serializer.save()
        self.assertEqual(user.username, 'newuser')
        self.assertTrue(user.check_password('newpass123'))

    def test_user_serializer_invalid_data(self):
        data = {'username': '', 'email': 'invalid', 'password': 'short'}  # Invalid username and email, short password
        serializer = UserSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('username', serializer.errors)
        self.assertIn('email', serializer.errors)

    def test_user_profile_serializer_valid_data(self):
        user_data = {'username': 'profileuser', 'email': 'profile@example.com', 'password': 'profilepass123'}
        data = {'user': user_data, 'shipping_address': 'Test Address'}
        serializer = UserProfileSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        profile = serializer.save()
        self.assertEqual(profile.user.username, 'profileuser')
        self.assertEqual(profile.shipping_address, 'Test Address')

    def test_user_profile_serializer_invalid_data(self):
        data = {'shipping_address': 'Test Address'} # missing user data
        serializer = UserProfileSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('user', serializer.errors)

    def test_vendor_profile_serializer_valid_data(self):
        user_data = {'username': 'vendoruser2', 'email': 'vendor2@example.com', 'password': 'vendorpass123'}
        data = {'user': user_data, 'store_name': 'Test Store 2'}
        serializer = VendorProfileSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        profile = serializer.save()
        self.assertEqual(profile.user.username, 'vendoruser2')
        self.assertEqual(profile.store_name, 'Test Store 2')

    def test_vendor_profile_serializer_invalid_data(self):
        data = {'store_name': 'Test Store 2'} # missing user data
        serializer = VendorProfileSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('user', serializer.errors)

    def test_product_serializer_valid_data(self):
        data = {'name': 'New Product', 'description': 'New description', 'price': 50.00, 'stock_level': 50, 'image_urls': [], 'vendor': self.vendor_user.pk}
        serializer = ProductSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        product = serializer.save()
        self.assertEqual(product.name, 'New Product')
        self.assertEqual(product.price, Decimal('50.00'))

    def test_product_serializer_invalid_data(self):
        data = {'name': '', 'description': 'New description', 'price': -50.00, 'stock_level': 50, 'image_urls': [], 'vendor': self.vendor_user.pk} #Invalid name and price
        serializer = ProductSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('name', serializer.errors)
        self.assertIn('price', serializer.errors)

    def test_shopping_cart_serializer_valid_data(self):
        data = {'user': self.user.pk}
        serializer = ShoppingCartSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        cart = serializer.save()
        self.assertEqual(cart.user, self.user)

    def test_shopping_cart_serializer_invalid_data(self):
        data = {'user': 999} # invalid user ID
        serializer = ShoppingCartSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('user', serializer.errors)

    def test_cart_item_serializer_valid_data(self):
        cart = ShoppingCart.objects.create(user=self.user)
        data = {'product': self.product.pk, 'quantity': 2, 'unit_price': 25.00}
        serializer = CartItemSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        cart_item = serializer.save(cart=cart)
        self.assertEqual(cart_item.product, self.product)
        self.assertEqual(cart_item.quantity, 2)

    def test_cart_item_serializer_invalid_data(self):
         data = {'product': 999, 'quantity': 2, 'unit_price': 25.00} # invalid product id
         serializer = CartItemSerializer(data=data)
         self.assertFalse(serializer.is_valid())
         self.assertIn('product', serializer.errors)

    def test_order_serializer_valid_data(self):
        data = {'user': self.user.pk, 'total_amount': 100.00, 'billing_info': 'Test billing info', 'shipping_info': 'Test shipping info', 'status': 'PENDING'}
        serializer = OrderSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        order = serializer.save()
        self.assertEqual(order.user, self.user)
        self.assertEqual(order.total_amount, Decimal('100.00'))

    def test_order_serializer_invalid_data(self):
        data = {'user': 999, 'total_amount': 100.00, 'billing_info': 'Test billing info', 'shipping_info': 'Test shipping info', 'status': 'PENDING'} #invalid user
        serializer = OrderSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('user', serializer.errors)

    def test_review_serializer_valid_data(self):
        data = {'product': self.product.pk, 'user': self.user.pk, 'rating': 5, 'comment': 'Test review'}
        serializer = ReviewSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        review = serializer.save()
        self.assertEqual(review.product, self.product)
        self.assertEqual(review.rating, 5)

    def test_review_serializer_invalid_data(self):
        data = {'product': self.product.pk, 'user': self.user.pk, 'rating': 6, 'comment': 'Test review'} #invalid rating
        serializer = ReviewSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('rating', serializer.errors)

    def test_discount_code_serializer_valid_data(self):
        data = {'code': 'SUMMER20', 'discount_percentage': 20.00, 'is_active': True}
        serializer = DiscountCodeSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        discount_code = serializer.save()
        self.assertEqual(discount_code.code, 'SUMMER20')
        self.assertEqual(discount_code.discount_percentage, Decimal('20.00'))

    def test_discount_code_serializer_invalid_data(self):
        data = {'code': '', 'discount_percentage': 120.00, 'is_active': True} #Invalid code and discount_percentage
        serializer = DiscountCodeSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('code', serializer.errors)
        self.assertIn('discount_percentage', serializer.errors)