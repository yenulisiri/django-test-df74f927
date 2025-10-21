from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import UserProfile, VendorProfile, Product, ShoppingCart, CartItem, Order, Review, DiscountCode
import json

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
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
        self.admin_user = User.objects.create_superuser(username='admin', email='admin@example.com', password='adminpass123')

    def test_user_create(self):
        url = reverse('register')
        data = {'username': 'newuser', 'email': 'new@example.com', 'password': 'newpass123'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 3) # 3 because of existing users

    def test_user_profile_create(self):
        self.client.force_authenticate(user=self.user)
        url = reverse('create-profile')
        data = {'user': {'username': 'testuser', 'email': 'test@example.com', 'password': 'testpass123'}, 'shipping_address': 'Test Address'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(UserProfile.objects.count(), 1)

    def test_vendor_profile_create(self):
        self.client.force_authenticate(user=self.vendor_user)
        url = reverse('create-vendor-profile')
        data = {'user': {'username': 'vendoruser', 'email': 'vendor@example.com', 'password': 'vendorpass123'}, 'store_name': 'Test Store'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(VendorProfile.objects.count(), 1)

    def test_product_list_create(self):
        self.client.force_authenticate(user=self.vendor_user)
        url = reverse('product-list-create')
        data = {'name': 'New Product', 'description': 'New description', 'price': 50.00, 'stock_level': 50, 'image_urls': [], 'vendor': self.vendor_user.pk}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Product.objects.count(), 2)

    def test_product_retrieve_update_destroy(self):
        self.client.force_authenticate(user=self.vendor_user)
        url = reverse('product-retrieve-update-destroy', args=[self.product.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = {'name': 'Updated Product', 'description': 'Updated description', 'price': 60.00, 'stock_level': 60, 'image_urls': [], 'vendor': self.vendor_user.pk}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.product.refresh_from_db()
        self.assertEqual(self.product.name, 'Updated Product')

        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Product.objects.count(), 0)

    def test_shoppingcart_retrieve_update_destroy(self):
        self.client.force_authenticate(user=self.user)
        shopping_cart = ShoppingCart.objects.create(user=self.user)
        url = reverse('shoppingcart-retrieve-update-destroy', args=[shopping_cart.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = {'user': self.user.pk}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(ShoppingCart.objects.count(), 0)

    def test_cartitem_create(self):
        self.client.force_authenticate(user=self.user)
        shopping_cart = ShoppingCart.objects.create(user=self.user)
        url = reverse('cartitem-create')
        data = {'product': self.product.pk, 'quantity': 2, 'unit_price': 25.00}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(CartItem.objects.count(), 1)

    def test_cartitem_retrieve_update_destroy(self):
        self.client.force_authenticate(user=self.user)
        shopping_cart = ShoppingCart.objects.create(user=self.user)
        cart_item = CartItem.objects.create(cart=shopping_cart, product=self.product, quantity=2, unit_price=25.00)
        url = reverse('cartitem-retrieve-update-destroy', args=[cart_item.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = {'product': self.product.pk, 'quantity': 3, 'unit_price': 25.00}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(CartItem.objects.count(), 0)

    def test_order_list_create(self):
        self.client.force_authenticate(user=self.user)
        url = reverse('order-list-create')
        data = {'total_amount': 100.00, 'billing_info': 'Test billing info', 'shipping_info': 'Test shipping info', 'status': 'PENDING'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Order.objects.count(), 1)

    def test_order_retrieve_update_destroy(self):
        self.client.force_authenticate(user=self.user)
        order = Order.objects.create(user=self.user, total_amount=100.00, billing_info='Test billing info', shipping_info='Test shipping info')
        url = reverse('order-retrieve-update-destroy', args=[order.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = {'total_amount': 120.00, 'billing_info': 'Updated billing info', 'shipping_info': 'Updated shipping info', 'status': 'SHIPPED', 'user': self.user.pk} # must include user
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Order.objects.count(), 0)

    def test_review_list_create(self):
        self.client.force_authenticate(user=self.user)
        url = reverse('review-list-create')
        data = {'product': self.product.pk, 'user': self.user.pk, 'rating': 5, 'comment': 'Test review'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Review.objects.count(), 1)

    def test_review_retrieve_update_destroy(self):
        self.client.force_authenticate(user=self.user)
        review = Review.objects.create(product=self.product, user=self.user, rating=5, comment='Test review')
        url = reverse('review-retrieve-update-destroy', args=[review.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = {'product': self.product.pk, 'user': self.user.pk, 'rating': 4, 'comment': 'Updated review'}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Review.objects.count(), 0)

    def test_discountcode_list_create(self):
        self.client.force_authenticate(user=self.admin_user)
        url = reverse('discountcode-list-create')
        data = {'code': 'SUMMER20', 'discount_percentage': 20.00, 'is_active': True}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(DiscountCode.objects.count(), 1)

    def test_discountcode_retrieve_update_destroy(self):
         self.client.force_authenticate(user=self.admin_user)
         discount_code = DiscountCode.objects.create(code='SUMMER20', discount_percentage=20.00, is_active=True)
         url = reverse('discountcode-retrieve-update-destroy', args=[discount_code.pk])
         response = self.client.get(url)
         self.assertEqual(response.status_code, status.HTTP_200_OK)

         data = {'code': 'WINTER10', 'discount_percentage': 10.00, 'is_active': False}
         response = self.client.put(url, data, format='json')
         self.assertEqual(response.status_code, status.HTTP_200_OK)

         response = self.client.delete(url)
         self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
         self.assertEqual(DiscountCode.objects.count(), 0)

    def test_moderate_review_api_view(self):
        self.client.force_authenticate(user=self.admin_user)
        review = Review.objects.create(product=self.product, user=self.user, rating=5, comment='Test review')
        url = reverse('moderate-review', args=[review.pk])

        data = {'action': 'APPROVE'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        review.refresh_from_db()
        self.assertEqual(review.status, 'APPROVE')

        data = {'action': 'REJECT'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        review.refresh_from_db()
        self.assertEqual(review.status, 'REJECT')

        data = {'action': 'INVALID'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_discountcode_list_create_permission(self):
        self.client.force_authenticate(user=self.user) #non-admin user
        url = reverse('discountcode-list-create')
        data = {'code': 'SUMMER20', 'discount_percentage': 20.00, 'is_active': True}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN) # forbidden because it's not admin user

    def test_discountcode_retrieve_update_destroy_permission(self):
        self.client.force_authenticate(user=self.user) #non-admin user
        discount_code = DiscountCode.objects.create(code='SUMMER20', discount_percentage=20.00, is_active=True)
        url = reverse('discountcode-retrieve-update-destroy', args=[discount_code.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN) # forbidden because it's not admin user

    def test_moderate_review_api_view_permission(self):
        self.client.force_authenticate(user=self.user) #non-admin user
        review = Review.objects.create(product=self.product, user=self.user, rating=5, comment='Test review')
        url = reverse('moderate-review', args=[review.pk])
        data = {'action': 'APPROVE'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)