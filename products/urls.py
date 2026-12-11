
from django.urls import path
from . import views

urlpatterns = [

    path('products/', views.product_list, name='product_list'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.view_cart, name='view_cart'),
    path('update-cart/<int:product_id>/', views.update_cart, name='update_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('my-orders/', views.my_orders, name='my_orders'),
    path('order-detail/<int:order_id>/', views.order_detail, name='order_detail'),
    path('add-to-wishlist/<int:product_id>/',views.add_to_wishlist,name='add_to_wishlist'),
    path('wishlist/', views.my_wishlist, name='my_wishlist'),
    path('remove-wishlist/<int:wishlist_id>/',views.remove_from_wishlist,name='remove_from_wishlist'),
    path('wishlist-add-to-cart/<int:product_id>/',views.wishlist_add_to_cart,name='wishlist_add_to_cart'),
    path('add-review/<int:product_id>/',views.add_review,name='add_review'),
    path('product-reviews/<int:product_id>/',views.view_reviews,name='view_reviews'),
] 


