import re
from decimal import Decimal

from django.db.models import Q

from catalog.models import Category, Product

MAX_PRODUCTS = 5
STOPWORDS = {
    'the', 'and', 'for', 'with', 'what', 'which', 'who', 'how', 'any', 'you',
    'are', 'have', 'has', 'can', 'does', 'do', 'is', 'in', 'on', 'of', 'to',
    'me', 'my', 'i', 'a', 'an', 'it', 'there', 'under', 'below', 'over',
    'stock', 'cheap', 'cheapest', 'show', 'tell', 'about', 'than', 'less',
    'more', 'price', 'much', 'need', 'want', 'looking', 'find', 'some',
    'eur', 'euro', 'euros',
    'sell', 'sells', 'product', 'products', 'item', 'items', 'anything',
    'something', 'available', 'shop', 'store', 'all', 'hello', 'please',
    'we', 'us', 'be', 'so', 'or', 'if', 'at', 'no', 'hi', 'am', 'up', 'ok',
    're', 've', 'll',
}
PRICE_PATTERN = re.compile(
    r'(?:under|below|less than|up to|max(?:imum)?)\s*(?:€|eur|euro|euros)?\s*(\d+(?:\.\d+)?)',
    re.IGNORECASE,
)


def extract_max_price(question):
    match = PRICE_PATTERN.search(question)
    return Decimal(match.group(1)) if match else None


def extract_keywords(question):
    words = re.findall(r'[a-zA-Z]{2,}', question.lower())
    keywords = []
    for word in words:
        if word in STOPWORDS:
            continue
        keywords.append(word[:-1] if word.endswith('s') else word)
    return keywords


def find_mentioned_categories(keywords):
    query = Q(pk__in=[])
    for word in keywords:
        query |= Q(name__iexact=word) | Q(name__iexact=f'{word}s')
    return list(Category.objects.filter(query))


def find_products(question, category=None, max_price=None):
    products = Product.objects.filter(is_active=True, stock__gt=0).select_related('category')

    if category:
        products = products.filter(category__slug=category)

    if max_price is None:
        max_price = extract_max_price(question)
    if max_price is not None:
        products = products.filter(price__lte=max_price)

    keywords = extract_keywords(question)
    mentioned = [] if category else find_mentioned_categories(keywords)
    if mentioned:
        products = products.filter(
            Q(category__in=mentioned) | Q(category__parent__in=mentioned)
        )
    elif keywords:
        query = Q()
        for word in keywords:
            query |= (
                Q(name__icontains=word)
                | Q(description__icontains=word)
                | Q(category__name__icontains=word)
            )
        products = products.filter(query)

    return list(products.order_by('price')[:MAX_PRODUCTS])
