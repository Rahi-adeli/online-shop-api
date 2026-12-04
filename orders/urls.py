from django.urls import path
from . import views

urlpatterns = [
    path('orders/', views.OrderCreateAPIView.as_view(), name='order-create'),
    path('orders/<int:pk>/',views.OrderDetailAPIView.as_view(), name='order-detail'),
]