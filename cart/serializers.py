from rest_framework import serializers
from .models import Cart,CartItem
from catalog.models import Product
from catalog.serializers import ProductSerializer


class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only = True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.filter(is_active = True),
        source='product',
        write_only=True,
    )

    line_total = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = ['id', 'product','product_id','quantity','line_total']

    def get_line_total (self,obj):
        return obj.product.price * obj.quantity


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many = True , read_only = True)
    total = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ['id','items','total']

    def get_total(self,obj):
        return sum(item.product.price*item.quantity for item in obj.items.all())
