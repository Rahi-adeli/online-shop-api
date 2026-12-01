from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .serializers import CartSerializer,CartItemSerializer
from .models import Cart


class CartAPIView(generics.RetrieveAPIView):
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
       cart, created = Cart.objects.get_or_create(user=self.request.user)
       return cart


class CartItemCreateAPIView(generics.CreateAPIView):
    serializer_class = CartItemSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
       cart, created = Cart.objects.get_or_create(user=self.request.user)
       serializer.save(cart=cart)