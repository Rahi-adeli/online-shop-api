from django.db import transaction
from rest_framework import generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from cart.models import Cart
from catalog.models import Product
from .models import Order, OrderItem
from .serializers import OrderSerializer
from django.conf import settings
import stripe


class OrderCreateAPIView(generics.ListCreateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user = self.request.user).order_by('-created_at')

    def create(self, request, *args, **kwargs):
        with transaction.atomic():
            cart, created = Cart.objects.get_or_create(user=request.user)
            items = cart.items.all()

            if not items.exists():
                raise ValidationError('Your cart is empty.')

            order = Order.objects.create(user=request.user)

            for item in items:
                product = Product.objects.select_for_update().get(pk=item.product_id)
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



class OrderDetailAPIView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)


class OrderCancelAPIView(generics.GenericAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)

    def post(self,request,*args,**kwargs):
        with transaction.atomic():
            order = self.get_object()

            if order.status != Order.Status.PENDING:
                raise ValidationError('Only pending orders can be cancelled.')

            for item in order.items.all():
                product = Product.objects.select_for_update().get(pk=item.product_id)
                product.stock += item.quantity
                product.save()

            order.status = Order.Status.CANCELLED
            order.save()

        return Response(OrderSerializer(order).data)


class PayOrderAPIView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)

    def post(self,request,pk):
        stripe.api_key = settings.STRIPE_SECRET_KEY

        order = self.get_object()
        if order.status != Order.Status.PENDING:
            raise ValidationError('This order is not waiting for payment.')

        item_list = []
        for item in order.items.all():
            item_list.append({
               'price_data': {
                   'currency':'eur',
                   'unit_amount':int(item.unit_price*100),
                   'product_data':{'name':item.product.name},
                },
                'quantity':item.quantity,
            })

        session = stripe.checkout.Session.create(
            mode='payment',
            line_items=item_list,
            metadata={'order_id': str(order.id)},
            success_url=f'{settings.SITE_URL}/paid/',
            cancel_url=f'{settings.SITE_URL}/cancelled/',
        )

        return Response({'checkout_url': session.url})

        