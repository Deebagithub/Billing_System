"""
Management command to remove specific denominations (0.25, 0.50, 1000)
"""
from django.core.management.base import BaseCommand
from billing.models import Denomination
from decimal import Decimal


class Command(BaseCommand):
    help = 'Remove denominations: 0.25, 0.50, and 1000.00'

    def handle(self, *args, **options):
        self.stdout.write('Removing denominations...')
        
        values_to_remove = [
            Decimal('0.25'),
            Decimal('0.50'),
            Decimal('1000.00'),
        ]
        
        for value in values_to_remove:
            try:
                denomination = Denomination.objects.get(value=value)
                denomination.delete()
                self.stdout.write(self.style.SUCCESS(f'Removed denomination: {value}'))
            except Denomination.DoesNotExist:
                self.stdout.write(self.style.WARNING(f'Denomination {value} does not exist'))
        
        self.stdout.write(self.style.SUCCESS('Removal completed!'))

