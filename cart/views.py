from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .serializers import CartSerializer
from .models import Cart


class CartAPIView(generics.RetrieveAPIView):
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
       cart, created = Cart.objects.get_or_create(user=self.request.user)
       return cart
