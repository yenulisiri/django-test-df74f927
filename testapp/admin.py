from django.contrib import admin
from .models import UserProfile, VendorProfile, Product, ShoppingCart, CartItem, Order, Review, DiscountCode

admin.site.register(UserProfile)
admin.site.register(VendorProfile)
admin.site.register(Product)
admin.site.register(ShoppingCart)
admin.site.register(CartItem)
admin.site.register(Order)
admin.site.register(Review)
admin.site.register(DiscountCode)