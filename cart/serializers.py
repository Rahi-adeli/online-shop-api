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


    def create(self,validated_data):
        cart = validated_data['cart']
        product = validated_data['product']
        quantity = validated_data['quantity']

        item, created = CartItem.objects.get_or_create(
            cart =  cart, product = product,
            defaults={'quantity': quantity}
        )
        if not created:
            item.quantity += quantity
            item.save()
        return item


    def validate_quantity(self, value):
        if value < 1:
            raise serializers.ValidationError('quantity must be at least 1.')
        return value

    def validate(self,attrs):
        user = self.context['request'].user
        product = attrs['product']

        existing = CartItem.objects.filter(cart__user = user,product = product).first()
        already = existing.quantity if existing else 0

        if already + attrs['quantity'] > product.stock:
            raise serializers.ValidationError('not enough in stock')
        return attrs

    def get_line_total (self,obj)-> float:
        return obj.product.price * obj.quantity



class CartItemUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CartItem
        fields = ['id','quantity']

    def validate_quantity(self,value):
        if value < 1:
            raise serializers.ValidationError('quantity must be at least 1.')
        if value > self.instance.product.stock:
            raise serializers.ValidationError('not enough product in stock.')
        return value 


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many = True , read_only = True)
    total = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ['id','items','total']

    def get_total(self,obj)-> float:
        return sum(item.product.price*item.quantity for item in obj.items.all())
