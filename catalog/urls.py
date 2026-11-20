from django.urls import path,include
from . import views

urlpatterns = [
    path('product/', views.ProductListAPIView.as_view(),name='product-list'),
    path('product/<slug:slug>/', views.ProductDetailAPIView.as_view(), name = 'product-detail')
]