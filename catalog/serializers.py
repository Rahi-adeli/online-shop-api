from rest_framework import serializers
from .models import Product,Category

class ProductSerializer(serializers.ModelSerializer):

    category = serializers.SlugRelatedField(
        slug_field ='slug',
        queryset = Category.objects.all(),
    )

    class Meta:
        model = Product
        fields = ['id','name', 'slug','category', 'description', 'price', 'stock','is_active']

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'parent']