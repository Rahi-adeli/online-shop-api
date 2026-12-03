
from django.urls import path,include

urlpatterns = [
    path('api/v1/', include('catalog.urls')),
    path('api/v1/auth/', include('accounts.urls')),
    path('api/v1/', include ('cart.urls')),
    path('api/v1/', include('orders.urls')),
]
