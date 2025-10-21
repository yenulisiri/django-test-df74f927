from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import UserProfile, VendorProfile, Product, ShoppingCart, CartItem, Order, Review, DiscountCode
from decimal import Decimal

class ModelTests(TestCase):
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

    def test_user_profile_creation(self):
        user_profile = UserProfile.objects.create(user=self.user)
        self.assertEqual(str(user_profile), 'testuser')

    def test_vendor_profile_creation(self):
        vendor_profile = VendorProfile.objects.create(user=self.vendor_user, store_name='Test Store')
        self.assertEqual(str(vendor_profile), 'Test Store')

    def test_product_creation(self):
        self.assertEqual(str(self.product), 'Test Product')
        self.assertEqual(self.product.price, Decimal('25.00'))
        self.assertEqual(self.product.stock_level, 100)

    def test_product_update_stock(self):
        self.product.update_stock(-10)
        self.assertEqual(self.product.stock_level, 90)
        self.product.update_stock(20)
        self.assertEqual(self.product.stock_level, 110)

    def test_shopping_cart_creation(self):
        shopping_cart = ShoppingCart.objects.create(user=self.user)
        self.assertEqual(str(shopping_cart), f"Cart for {self.user.username}")

    def test_cart_item_creation(self):
        shopping_cart = ShoppingCart.objects.create(user=self.user)
        cart_item = CartItem.objects.create(
            cart=shopping_cart,
            product=self.product,
            quantity=2,
            unit_price=self.product.price
        )
        self.assertIn("x Test Product in Cart", str(cart_item))

    def test_order_creation(self):
        order = Order.objects.create(
            user=self.user,
            total_amount=100.00,
            billing_info='Test billing info',
            shipping_info='Test shipping info'
        )
        self.assertIn("Order #", str(order))
        self.assertIn(f"by {self.user.username}", str(order))

    def test_order_update_status(self):
        order = Order.objects.create(
            user=self.user,
            total_amount=100.00,
            billing_info='Test billing info',
            shipping_info='Test shipping info'
        )
        order.update_status('SHIPPED')
        self.assertEqual(order.status, 'SHIPPED')

    def test_review_creation(self):
        review = Review.objects.create(
            product=self.product,
            user=self.user,
            rating=5,
            comment='Test review'
        )
        self.assertIn("Review for Test Product by testuser", str(review))

    def test_review_moderate(self):
        review = Review.objects.create(
            product=self.product,
            user=self.user,
            rating=5,
            comment='Test review'
        )
        review.moderate('APPROVE')
        self.assertEqual(review.status, 'APPROVE')
        review.moderate('REJECT')
        self.assertEqual(review.status, 'REJECT')
        with self.assertRaises(ValueError):
            review.moderate('INVALID')

    def test_discount_code_creation(self):
        discount_code = DiscountCode.objects.create(code='TESTCODE', discount_percentage=10.00)
        self.assertEqual(str(discount_code), 'TESTCODE')

    def test_shopping_cart_calculate_total(self):
        cart = ShoppingCart.objects.create(user=self.user)
        CartItem.objects.create(cart=cart, product=self.product, quantity=2, unit_price=Decimal('25.00'))
        CartItem.objects.create(cart=cart, product=self.product, quantity=1, unit_price=Decimal('10.00')) #another product, for demo purposes
        total = cart.calculate_total()
        self.assertEqual(total, Decimal('60.00'))
        self.assertEqual(cart.total_amount, Decimal('60.00'))  # Check if total_amount is also updated