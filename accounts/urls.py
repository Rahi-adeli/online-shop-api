from django.urls import path 
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import MeAPIView, RegisterAPIView

urlpatterns = [
    path('login/', TokenObtainPairView.as_view(), name = 'login'),
    path('refresh/', TokenRefreshView.as_view(), name = 'token-refresh'),
    path('me/', MeAPIView.as_view(), name = 'me'),
    path('register/', RegisterAPIView.as_view(), name='register'),
]

