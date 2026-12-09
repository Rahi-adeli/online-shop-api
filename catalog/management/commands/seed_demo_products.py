from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import Category, Product


# (slug, name)
CATEGORIES = [
    ('shoes', 'Shoes'),
    ('bags', 'Bags'),
    ('clothing', 'Clothing'),
    ('accessories', 'Accessories'),
]

# (category slug, name, slug, description, price, stock)
PRODUCTS = [
    ('shoes', 'Trailblazer Running Shoes', 'trailblazer-running-shoes',
     'Lightweight running shoes with a cushioned sole and breathable mesh.',
     Decimal('89.99'), 25),
    ('shoes', 'Classic Leather Sneakers', 'classic-leather-sneakers',
     'Everyday low-top sneakers in smooth leather.',
     Decimal('74.50'), 18),
    ('shoes', 'Harbor Chelsea Boots', 'harbor-chelsea-boots',
     'Suede ankle boots with elastic side panels.',
     Decimal('129.00'), 9),

    ('bags', 'Metro Commuter Backpack', 'metro-commuter-backpack',
     'Water-resistant backpack with a padded laptop sleeve.',
     Decimal('64.95'), 30),
    ('bags', 'Canvas Market Tote', 'canvas-market-tote',
     'Sturdy cotton canvas tote with reinforced handles.',
     Decimal('18.00'), 50),
    ('bags', 'Weekender Duffel Bag', 'weekender-duffel-bag',
     'Roomy duffel with a shoe compartment and shoulder strap.',
     Decimal('95.00'), 12),

    ('clothing', 'Organic Cotton T-Shirt', 'organic-cotton-t-shirt',
     'Soft crew-neck tee made from organic cotton.',
     Decimal('22.00'), 45),
    ('clothing', 'Everyday Pullover Hoodie', 'everyday-pullover-hoodie',
     'Fleece-lined hoodie with a front pocket.',
     Decimal('54.90'), 27),
    ('clothing', 'Slim Fit Denim Jeans', 'slim-fit-denim-jeans',
     'Stretch denim jeans with a classic five-pocket cut.',
     Decimal('68.00'), 22),

    ('accessories', 'Minimalist Leather Wallet', 'minimalist-leather-wallet',
     'Slim bifold wallet with six card slots.',
     Decimal('34.99'), 40),
    ('accessories', 'Merino Wool Beanie', 'merino-wool-beanie',
     'Warm ribbed beanie in soft merino wool.',
     Decimal('24.50'), 35),
    ('accessories', 'Polarized Aviator Sunglasses', 'polarized-aviator-sunglasses',
     'Metal-frame sunglasses with polarized UV400 lenses.',
     Decimal('49.00'), 3),
]


class Command(BaseCommand):
    help = 'Create demo categories and products. Safe to run more than once.'

    @transaction.atomic
    def handle(self, *args, **options):
        categories = {}
        categories_created = 0
        for slug, name in CATEGORIES:
            category, created = Category.objects.get_or_create(
                slug=slug, defaults={'name': name},
            )
            categories[slug] = category
            categories_created += created

        products_created = 0
        for category_slug, name, slug, description, price, stock in PRODUCTS:
            _, created = Product.objects.get_or_create(
                slug=slug,
                defaults={
                    'category': categories[category_slug],
                    'name': name,
                    'description': description,
                    'price': price,
                    'stock': stock,
                    'is_active': True,
                },
            )
            products_created += created

        self.stdout.write(self.style.SUCCESS(
            f'Created {categories_created} categories '
            f'and {products_created} products.'
        ))
