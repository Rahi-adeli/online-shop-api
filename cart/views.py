from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .serializers import CartSerializer,CartItemSerializer,CartItemUpdateSerializer
from .models import Cart, CartItem


class CartAPIView(generics.RetrieveDestroyAPIView):
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]


    def perform_destroy(self,instance):
        instance.items.all().delete()


    def get_object(self):
       cart, created = Cart.objects.get_or_create(user=self.request.user)
       return cart


class CartItemCreateAPIView(generics.CreateAPIView):
    serializer_class = CartItemSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
       cart, created = Cart.objects.get_or_create(user=self.request.user)
       serializer.save(cart=cart)


class CartItemDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CartItemUpdateSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return CartItem.objects.filter(cart__user = self.request.user)