from django.urls import path
from . import views

urlpatterns = [
    path('cart/', views.CartAPIView.as_view(), name = 'cart'),
    path('cart/items/',views.CartItemCreateAPIView.as_view(), name='cart_item_add'),
    path('cart/items/<int:pk>/', views.CartItemDetailAPIView.as_view(), name = 'cart-item-detail')
]
