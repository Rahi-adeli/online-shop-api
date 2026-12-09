from rest_framework import generics,filters
from .models import Product,Category
from .serializers import ProductSerializer, CategorySerializer
from .permissions import IsAdminOrReadOnly
from django_filters.rest_framework import DjangoFilterBackend
from .filters import ProductFilter
from django.core.cache import cache
from rest_framework.response import Response



class ProductListAPIView(generics.ListCreateAPIView):
    queryset = Product.objects.filter(is_active = True).select_related('category')
    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend,filters.SearchFilter, filters.OrderingFilter]
    filterset_class = ProductFilter
    search_fields = ['name','description']
    ordering_fields = ['price', 'created_at']

    def list(self,request,*args,**kwargs):
        key = f'product:list:{request.get_full_path()}'
        data = cache.get(key)

        if data is None:
            response = super().list(request,*args,**kwargs)
            cache.set(key, response.data, 300)
            return response
        return Response(data)
    

class ProductDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    
    serializer_class = ProductSerializer
    lookup_field = 'slug'
    permission_classes = [IsAdminOrReadOnly]

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save()

    def get_queryset(self):
        if self.request.user.is_staff:
            return Product.objects.all().select_related('category')
        return Product.objects.filter(is_active = True).select_related('category')

class CategoryListAPIView(generics.ListAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

