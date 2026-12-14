from rest_framework import serializers

from catalog.serializers import ProductSerializer


class AskSerializer(serializers.Serializer):
    question = serializers.CharField(max_length=500)
    category = serializers.SlugField(required=False)
    max_price = serializers.DecimalField(max_digits=10, decimal_places=2, required=False, min_value=0)


class AnswerSerializer(serializers.Serializer):
    answer = serializers.CharField()
    products = ProductSerializer(many=True)
