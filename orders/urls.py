from django.urls import path
from . import views

urlpatterns = [
    path('orders/', views.OrderCreateAPIView.as_view(), name='order-create'),
    path('orders/<int:pk>/',views.OrderDetailAPIView.as_view(), name='order-detail'),
    path('orders/<int:pk>/cancel/', views.OrderCancelAPIView.as_view(), name='order-cancel'),
    path('orders/<int:pk>/pay/', views.PayOrderAPIView.as_view(), name='order-pay'),
]