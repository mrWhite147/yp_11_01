from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from yp_ell.views import (index, product_detail, cart_detail, add_to_cart, remove_from_cart, order_create, order_list, profile_view, register, update_cart,
admin_dashboard, admin_products, admin_product_upsert, admin_product_delete, admin_categories, admin_category_upsert, admin_orders, admin_reviews, admin_review_delete,
admin_order_detail, admin_order_update, admin_order_delete, admin_order_create, admin_order_item_add, admin_review_upsert, admin_brand_upsert, admin_brand_delete, admin_brands,
admin_promocodes, admin_suppliers, admin_supplier_upsert, admin_supplier_delete, admin_promocode_upsert, admin_category_delete)
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('api/', include('api_shop.urls')),
    path('admin/', admin.site.urls),

    path('', index, name='home'),
    path('product/<int:pk>/', product_detail, name='product_detail'),

    path('register/', register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('profile/', profile_view, name='profile'),

    path('cart/', cart_detail, name='cart_detail'),
    path('cart/add/<int:product_id>/', add_to_cart, name='add_to_cart'),
    path('cart/update/<int:product_id>/<str:action>/', update_cart, name='update_cart'),
    path('cart/remove/<int:product_id>/', remove_from_cart, name='remove_from_cart'),

    path('order/create/', order_create, name='order_create'),
    path('my-orders/', order_list, name='order_list'),

    path('my-admin/', admin_dashboard, name='admin_dashboard'),

    path('my-admin/products/', admin_products, name='admin_products'),
    path('my-admin/products/add/', admin_product_upsert, name='admin_product_add'),
    path('my-admin/products/edit/<int:pk>/', admin_product_upsert, name='admin_product_edit'),
    path('my-admin/products/delete/<int:pk>/', admin_product_delete, name='admin_product_delete'),

    path('my-admin/categories/', admin_categories, name='admin_categories'),
    path('my-admin/categories/add/', admin_category_upsert, name='admin_category_add'),
    path('my-admin/categories/edit/<int:pk>/', admin_category_upsert, name='admin_category_edit'),
    path('my-admin/categories/delete/<int:pk>/', admin_category_delete, name='admin_category_delete'),


    path('my-admin/orders/', admin_orders, name='admin_orders'),
    path('my-admin/reviews/', admin_reviews, name='admin_reviews'),
    path('my-admin/reviews/delete/<int:pk>/', admin_review_delete, name='admin_review_delete'),

    path('my-admin/orders/<int:pk>/', admin_order_detail, name='admin_order_detail'),
    path('my-admin/orders/edit/<int:pk>/', admin_order_update, name='admin_order_edit'),
    path('my-admin/orders/delete/<int:pk>/', admin_order_delete, name='admin_order_delete'),
    path('my-admin/orders/add/', admin_order_create, name='admin_order_add'),
    path('my-admin/orders/<int:pk>/add-item/', admin_order_item_add, name='admin_order_item_add'),

    path('my-admin/reviews/add/', admin_review_upsert, name='admin_review_add'),
    path('my-admin/reviews/edit/<int:pk>/', admin_review_upsert, name='admin_review_edit'),

    path('my-admin/brands/', admin_brands, name='admin_brands'),
    path('my-admin/brands/add/', admin_brand_upsert, name='admin_brand_add'),
    path('my-admin/brands/edit/<int:pk>/', admin_brand_upsert, name='admin_brand_edit'),
    path('my-admin/brands/delete/<int:pk>/', admin_brand_delete, name='admin_brand_delete'),

    path('my-admin/suppliers/', admin_suppliers, name='admin_suppliers'),
    path('my-admin/suppliers/add/', admin_supplier_upsert, name='admin_supplier_add'),
    path('my-admin/suppliers/edit/<int:pk>/', admin_supplier_upsert, name='admin_supplier_edit'),
    path('my-admin/suppliers/delete/<int:pk>/', admin_supplier_delete, name='admin_supplier_delete'),

    path('my-admin/promocodes/', admin_promocodes, name='admin_promocodes'),
    path('my-admin/promocodes/add/', admin_promocode_upsert, name='admin_promocode_add'),
    path('my-admin/promocodes/edit/<int:pk>/', admin_promocode_upsert, name='admin_promocode_edit'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
