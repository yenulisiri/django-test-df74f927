from django.urls import path
from . import views

urlpatterns = [
    path('users/register/', views.UserCreate.as_view(), name='register'),
    path('users/profile/create/', views.UserProfileCreate.as_view(), name='create-profile'),
    path('vendors/profile/create/', views.VendorProfileCreate.as_view(), name='create-vendor-profile'),

    path('products/', views.ProductListCreate.as_view(), name='product-list-create'),
    path('products/<int:pk>/', views.ProductRetrieveUpdateDestroy.as_view(), name='product-retrieve-update-destroy'),

    path('shoppingcarts/<int:pk>/', views.ShoppingCartRetrieveUpdateDestroy.as_view(), name='shoppingcart-retrieve-update-destroy'),
    path('cartitems/', views.CartItemCreate.as_view(), name='cartitem-create'),
    path('cartitems/<int:pk>/', views.CartItemRetrieveUpdateDestroy.as_view(), name='cartitem-retrieve-update-destroy'),

    path('orders/', views.OrderListCreate.as_view(), name='order-list-create'),
    path('orders/<int:pk>/', views.OrderRetrieveUpdateDestroy.as_view(), name='order-retrieve-update-destroy'),

    path('reviews/', views.ReviewListCreate.as_view(), name='review-list-create'),
    path('reviews/<int:pk>/', views.ReviewRetrieveUpdateDestroy.as_view(), name='review-retrieve-update-destroy'),

    path('discountcodes/', views.DiscountCodeListCreate.as_view(), name='discountcode-list-create'),
    path('discountcodes/<int:pk>/', views.DiscountCodeRetrieveUpdateDestroy.as_view(), name='discountcode-retrieve-update-destroy'),

    path('reviews/moderate/<int:pk>/', views.ModerateReviewAPIView.as_view(), name='moderate-review'),
]