import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from cart.models import CartItem
from catalog.models import Category, Product


pytestmark = pytest.mark.django_db
User = get_user_model()


def make_user(username='maya'):
    return User.objects.create_user(
        username=username, email=f'{username}@example.com', password='Str0ng-pass-123',
    )


def make_product(stock=5):
    category, _ = Category.objects.get_or_create(name='Shoes', slug='shoes')
    return Product.objects.create(
        category=category, name='Red shoe', slug='red-shoe', price='10.00', stock=stock,
    )


def test_anonymous_cannot_see_cart():
    client = APIClient()

    response = client.get('/api/v1/cart/')

    assert response.status_code == 401


def test_add_item_to_cart():
    user = make_user()
    product = make_product()
    client = APIClient()
    client.force_authenticate(user=user)

    response = client.post(
        '/api/v1/cart/items/', {'product_id': product.id, 'quantity': 2}, format='json',
    )

    assert response.status_code == 201
    assert CartItem.objects.filter(cart__user=user, product=product, quantity=2).exists()
