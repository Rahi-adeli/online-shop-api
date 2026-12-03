from django.db import transaction
from rest_framework import generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from cart.models import Cart
from catalog.models import Product
from .models import Order, OrderItem
from .serializers import OrderSerializer

class OrderCreateAPIView(generics.CreateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        with transaction.atomic():
            cart, created = Cart.objects.get_or_create(user=request.user)
            items = cart.items.all()

            if not items.exists():
                raise ValidationError('Your cart is empty.')

            order = Order.objects.create(user=request.user)

            for item in items:
                product = item.product

                if item.quantity > product.stock:
                    raise ValidationError(f'Not enough stock for {product.name}.')

                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=item.quantity,
                    unit_price=product.price,
                )

                product.stock -= item.quantity
                product.save()

            items.delete()

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)