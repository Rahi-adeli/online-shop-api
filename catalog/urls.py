from django.urls import path,include
from . import views

urlpatterns = [
    path('products/', views.ProductListAPIView.as_view(),name='product-list'),
    path('products/<slug:slug>/', views.ProductDetailAPIView.as_view(), name = 'product-detail'),
    path('categories/', views.CategoryListAPIView.as_view(),name = 'category-list'),
]