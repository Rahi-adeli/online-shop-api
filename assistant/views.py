from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from catalog.serializers import ProductSerializer

from .llm import LLMUnavailable, ask_llm
from .prompts import build_prompt
from .retrieval import find_products
from .serializers import AnswerSerializer, AskSerializer

NO_MATCH_ANSWER = 'Sorry, I could not find a matching product in stock.'


class AskAssistantAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(request=AskSerializer, responses={200: AnswerSerializer})
    def post(self, request):
        serializer = AskSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        products = find_products(
            data['question'],
            category=data.get('category'),
            max_price=data.get('max_price'),
        )
        if not products:
            return Response({'answer': NO_MATCH_ANSWER, 'products': []})

        try:
            answer = ask_llm(build_prompt(data['question'], products))
        except LLMUnavailable:
            return Response(
                {'detail': 'The assistant is not available right now.'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        return Response({
            'answer': answer,
            'products': ProductSerializer(products, many=True).data,
        })
