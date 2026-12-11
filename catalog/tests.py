import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from catalog.models import Category, Product


pytestmark = pytest.mark.django_db
User = get_user_model()


def make_user(username='maya', is_staff=False):
    return User.objects.create_user(
        username=username, email=f'{username}@example.com',
        password='Str0ng-pass-123', is_staff=is_staff,
    )


def make_product(name='Red shoe', slug='red-shoe', price='10.00', category_slug='shoes'):
    category, _ = Category.objects.get_or_create(name=category_slug.title(), slug=category_slug)
    return Product.objects.create(
        category=category, name=name, slug=slug, price=price, stock=5,
    )


def product_payload():
    return {
        'name': 'Blue bag',
        'slug': 'blue-bag',
        'category': 'bags',
        'description': 'A blue bag',
        'price': '25.00',
        'stock': 4,
    }


def test_list_products():
    make_product()
    client = APIClient()

    response = client.get('/api/v1/products/')

    assert response.status_code == 200
    assert len(response.data['results']) == 1


def test_staff_can_create_product():
    Category.objects.create(name='Bags', slug='bags')
    client = APIClient()
    client.force_authenticate(user=make_user(is_staff=True))

    response = client.post('/api/v1/products/', product_payload(), format='json')

    assert response.status_code == 201
    assert Product.objects.filter(slug='blue-bag').exists()


def test_normal_user_cannot_create_product():
    Category.objects.create(name='Bags', slug='bags')
    client = APIClient()
    client.force_authenticate(user=make_user())

    response = client.post('/api/v1/products/', product_payload(), format='json')

    assert response.status_code == 403
    assert not Product.objects.filter(slug='blue-bag').exists()


def test_filter_by_category():
    make_product()
    make_product(name='Blue bag', slug='blue-bag', category_slug='bags')
    client = APIClient()

    response = client.get('/api/v1/products/?category=shoes')

    assert response.status_code == 200
    assert [p['slug'] for p in response.data['results']] == ['red-shoe']


def test_filter_by_max_price():
    make_product(price='10.00')
    make_product(name='Gold watch', slug='gold-watch', price='500.00')
    client = APIClient()

    response = client.get('/api/v1/products/?max_price=50')

    assert response.status_code == 200
    assert [p['slug'] for p in response.data['results']] == ['red-shoe']
