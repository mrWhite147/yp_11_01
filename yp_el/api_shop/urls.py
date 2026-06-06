from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import *

router = DefaultRouter()

router.register(r'products', ProductViewSet, basename='products')
router.register(r'categories', CategoryViewSet, basename='categories')
router.register(r'brands', BrandViewSet, basename='brands')
router.register(r'suppliers', SupplierViewSet, basename='suppliers')
router.register(r'profiles', CustomerProfileViewSet, basename='profiles')
router.register(r'orders', OrderViewSet, basename='orders')
router.register(r'order-items', OrderItemViewSet, basename='order-items')
router.register(r'reviews', ReviewViewSet, basename='reviews')
router.register(r'promocodes', PromoCodeViewSet, basename='promocodes')

urlpatterns = [
    path('', include(router.urls)),
]