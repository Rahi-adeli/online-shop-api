from rest_framework import serializers
from catalog.serializers import ProductSerializer
from .models import Order,OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    line_total = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = ['id','product','quantity','unit_price','line_total']

    def get_line_total(self,obj)-> float:
        return obj.unit_price*obj.quantity


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many = True, read_only = True)
    total = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = ['id', 'status', 'created_at', 'items', 'total']

    def get_total(self,obj)-> float:
        return sum(items.unit_price*items.quantity for items in obj.items.all())



