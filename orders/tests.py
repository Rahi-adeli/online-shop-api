import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from orders.models import Order, OrderItem
from cart.models import Cart, CartItem
from catalog.models import Category, Product


pytestmark = pytest.mark.django_db
User = get_user_model()


def make_user(username='maya'):
    return User.objects.create_user(
        username=username, email=f'{username}@example.com', password='Str0ng-pass-123',
    )


def make_client(user):
    client = APIClient()
    client.force_authenticate(user=user)
    return client


def make_product(stock=5, price='10.00', slug='red-shoe'):
    category, _ = Category.objects.get_or_create(name='Shoes', slug='shoes')
    return Product.objects.create(
        category=category, name='Red shoe', slug=slug, price=price, stock=stock,
    )


def make_order(user, product, quantity=2):
    order = Order.objects.create(user=user)
    OrderItem.objects.create(
        order=order, product=product, quantity=quantity, unit_price=product.price,
    )
    return order


def test_pay_order():
    user = make_user()
    order = make_order(user, make_product())
    client = make_client(user)

    response = client.post(f'/api/v1/orders/{order.id}/pay/')

    assert response.status_code == 200
    order.refresh_from_db()
    assert order.status == Order.Status.PAID


def test_pay_twice_gives_400():
    user = make_user()
    order = make_order(user, make_product())
    client = make_client(user)
    url = f'/api/v1/orders/{order.id}/pay/'

    first = client.post(url)
    assert first.status_code == 200
    second = client.post(url)
    assert second.status_code == 400
    order.refresh_from_db()
    assert order.status == Order.Status.PAID


def test_order_more_than_stock_gives_400():
    user = make_user()
    product = make_product(stock=1)
    CartItem.objects.create(cart=Cart.objects.create(user=user), product=product, quantity=3)
    client = make_client(user)

    response = client.post('/api/v1/orders/')

    assert response.status_code == 400
    product.refresh_from_db()
    assert product.stock == 1
    assert Order.objects.count() == 0


def test_checkout_reduces_stock():
    user = make_user()
    product = make_product(stock=5)
    CartItem.objects.create(cart=Cart.objects.create(user=user), product=product, quantity=2)
    client = make_client(user)

    response = client.post('/api/v1/orders/')

    assert response.status_code == 201
    product.refresh_from_db()
    assert product.stock == 3


def test_cancel_restores_stock():
    user = make_user()
    product = make_product(stock=3)
    order = make_order(user, product, quantity=2)
    client = make_client(user)

    response = client.post(f'/api/v1/orders/{order.id}/cancel/')

    assert response.status_code == 200
    product.refresh_from_db()
    assert product.stock == 5
    order.refresh_from_db()
    assert order.status == Order.Status.CANCELLED


def test_other_user_cannot_see_or_cancel_my_order():
    order = make_order(make_user('sara'), make_product())
    client = make_client(make_user('omid'))

    detail = client.get(f'/api/v1/orders/{order.id}/')
    assert detail.status_code == 404
    cancel = client.post(f'/api/v1/orders/{order.id}/cancel/')
    assert cancel.status_code == 404
    order.refresh_from_db()
    assert order.status == Order.Status.PENDING
