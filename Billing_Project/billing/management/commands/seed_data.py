"""
Management command to seed initial data for products and denominations
"""
from django.core.management.base import BaseCommand
from billing.models import Product, Denomination
from decimal import Decimal


class Command(BaseCommand):
    help = 'Seed initial data for products and denominations'

    def handle(self, *args, **options):
        self.stdout.write('Seeding data...')
        
        # Create products
        products_data = [
            {
                'product_id': 'P001',
                'name': 'Product 1',
                'available_stocks': 100,
                'price': Decimal('50.00'),
                'tax_percentage': Decimal('10.00')
            },
            {
                'product_id': 'P002',
                'name': 'Product 2',
                'available_stocks': 50,
                'price': Decimal('75.00'),
                'tax_percentage': Decimal('12.50')
            },
            {
                'product_id': 'P003',
                'name': 'Product 3',
                'available_stocks': 200,
                'price': Decimal('100.00'),
                'tax_percentage': Decimal('15.00')
            },
            {
                'product_id': 'P004',
                'name': 'Product 4',
                'available_stocks': 30,
                'price': Decimal('150.00'),
                'tax_percentage': Decimal('18.00')
            },
            {
                'product_id': 'P005',
                'name': 'Product 5',
                'available_stocks': 80,
                'price': Decimal('200.00'),
                'tax_percentage': Decimal('20.00')
            },
        ]
        
        for product_data in products_data:
            product, created = Product.objects.get_or_create(
                product_id=product_data['product_id'],
                defaults=product_data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created product: {product.product_id}'))
            else:
                self.stdout.write(self.style.WARNING(f'Product already exists: {product.product_id}'))
        
        # Create denominations (common currency denominations)
        denominations_data = [
            {'value': Decimal('500.00'), 'count': 200},
            {'value': Decimal('200.00'), 'count': 300},
            {'value': Decimal('100.00'), 'count': 500},
            {'value': Decimal('50.00'), 'count': 500},
            {'value': Decimal('20.00'), 'count': 500},
            {'value': Decimal('10.00'), 'count': 500},
            {'value': Decimal('5.00'), 'count': 500},
            {'value': Decimal('2.00'), 'count': 500},
            {'value': Decimal('1.00'), 'count': 1000},
        ]
        
        for denom_data in denominations_data:
            denomination, created = Denomination.objects.get_or_create(
                value=denom_data['value'],
                defaults=denom_data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created denomination: {denomination.value}'))
            else:
                self.stdout.write(self.style.WARNING(f'Denomination already exists: {denomination.value}'))
        
        self.stdout.write(self.style.SUCCESS('Data seeding completed successfully!'))

