import pytest
import requests
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from assistant.llm import LLMUnavailable, ask_llm
from assistant.prompts import build_prompt
from assistant.retrieval import extract_max_price, find_products
from catalog.models import Category, Product


pytestmark = pytest.mark.django_db
User = get_user_model()
URL = '/api/v1/assistant/ask/'


def make_client():
    user = User.objects.create_user(
        username='maya', email='maya@example.com', password='Str0ng-pass-123',
    )
    client = APIClient()
    client.force_authenticate(user=user)
    return client


def make_product(name='Red shoe', slug='red-shoe', price='10.00', stock=5, category_name='Shoes'):
    category, _ = Category.objects.get_or_create(
        name=category_name, slug=category_name.lower(),
    )
    return Product.objects.create(
        category=category, name=name, slug=slug, price=price, stock=stock,
    )


@pytest.fixture
def fake_llm(monkeypatch):
    calls = []

    def fake(prompt):
        calls.append(prompt)
        return 'The Red shoe is in stock.'

    monkeypatch.setattr('assistant.views.ask_llm', fake)
    return calls


def test_anonymous_gets_401():
    client = APIClient()

    response = client.post(URL, {'question': 'any shoes?'}, format='json')

    assert response.status_code == 401


def test_empty_question_gives_400():
    client = make_client()

    response = client.post(URL, {'question': ''}, format='json')

    assert response.status_code == 400


def test_answer_comes_with_real_products(fake_llm):
    make_product()
    client = make_client()

    response = client.post(URL, {'question': 'Do you have shoes?'}, format='json')

    assert response.status_code == 200
    assert response.data['answer'] == 'The Red shoe is in stock.'
    assert [p['slug'] for p in response.data['products']] == ['red-shoe']
    assert 'Red shoe' in fake_llm[0]


def test_no_matching_product_skips_the_model(fake_llm):
    client = make_client()

    response = client.post(URL, {'question': 'Do you have shoes?'}, format='json')

    assert response.status_code == 200
    assert response.data['products'] == []
    assert fake_llm == []


def test_out_of_stock_product_is_not_sent_to_the_model(fake_llm):
    make_product(stock=0)
    client = make_client()

    response = client.post(URL, {'question': 'Do you have shoes?'}, format='json')

    assert response.data['products'] == []
    assert fake_llm == []


def test_price_in_question_filters_products(fake_llm):
    make_product(name='Red shoe', slug='red-shoe', price='10.00')
    make_product(name='Gold shoe', slug='gold-shoe', price='500.00')
    client = make_client()

    response = client.post(URL, {'question': 'Which shoes under 50 euro?'}, format='json')

    assert [p['slug'] for p in response.data['products']] == ['red-shoe']


def test_category_field_filters_products(fake_llm):
    make_product()
    make_product(name='Blue bag', slug='blue-bag', category_name='Bags')
    client = make_client()

    response = client.post(URL, {'question': 'What do you sell?', 'category': 'bags'}, format='json')

    assert [p['slug'] for p in response.data['products']] == ['blue-bag']


def test_model_down_gives_503(monkeypatch):
    def broken(prompt):
        raise LLMUnavailable('connection refused')

    monkeypatch.setattr('assistant.views.ask_llm', broken)
    make_product()
    client = make_client()

    response = client.post(URL, {'question': 'Do you have shoes?'}, format='json')

    assert response.status_code == 503


def test_extract_max_price():
    assert extract_max_price('bags under 50 euro') == 50
    assert extract_max_price('anything below €30.5') == pytest.approx(30.5)
    assert extract_max_price('just bags') is None


def test_find_products_matches_plural_keyword():
    make_product(name='Blue bag', slug='blue-bag', category_name='Bags')
    make_product()

    products = find_products('Which bags do you have?')

    assert [p.slug for p in products] == ['blue-bag']


def make_duffel():
    duffel = make_product(name='Duffel', slug='duffel', category_name='Bags')
    duffel.description = 'Has a shoe compartment.'
    duffel.save()


def test_category_in_question_excludes_other_categories():
    make_product()
    make_duffel()

    products = find_products('Which shoes under 100 euro do you have?')

    assert [p.slug for p in products] == ['red-shoe']


def test_category_in_question_does_not_fall_back_to_other_categories():
    make_product(price='500.00')
    make_duffel()

    assert find_products('Which shoes under 100 euro do you have?') == []


@pytest.mark.parametrize('question', ['Do you sell TVs?', 'Do you sell TV?'])
def test_unknown_product_skips_the_model(fake_llm, question):
    make_product()
    client = make_client()

    response = client.post(URL, {'question': question}, format='json')

    assert response.data['products'] == []
    assert fake_llm == []


@pytest.mark.parametrize('question', ['What do you sell?', 'What products are available?'])
def test_general_question_lists_products(question):
    make_product()

    assert [p.slug for p in find_products(question)] == ['red-shoe']


def test_prompt_contains_question_and_product():
    product = make_product()

    prompt = build_prompt('Do you have shoes?', [product])

    assert 'Do you have shoes?' in prompt
    assert 'Red shoe' in prompt
    assert '10.00 EUR' in prompt


def test_ask_llm_reads_response_field(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {'response': '  Hello  '}

    monkeypatch.setattr(requests, 'post', lambda *args, **kwargs: FakeResponse())

    assert ask_llm('hi') == 'Hello'


def test_ask_llm_raises_when_ollama_is_down(monkeypatch):
    def refuse(*args, **kwargs):
        raise requests.ConnectionError('refused')

    monkeypatch.setattr(requests, 'post', refuse)

    with pytest.raises(LLMUnavailable):
        ask_llm('hi')
