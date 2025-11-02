from decimal import Decimal
from .models import Denomination


def calculate_balance_denominations(balance_amount):
    """
    Calculate the denominations needed to give balance to customer.
    Uses greedy algorithm to find the optimal combination.
    """
    if balance_amount <= 0:
        return {}
    
    balance = Decimal(str(balance_amount))
    # Exclude 0.25, 0.50, and 1000 denominations
    excluded_values = [Decimal('0.25'), Decimal('0.50'), Decimal('1000.00')]
    denominations = Denomination.objects.filter(count__gt=0).exclude(value__in=excluded_values).order_by('-value')
    
    result = {}
    remaining_balance = balance
    
    for denom in denominations:
        if remaining_balance <= 0:
            break
        
        needed = int(remaining_balance / denom.value)
        available = min(needed, denom.count)
        
        if available > 0:
            result[str(denom.value)] = available
            remaining_balance -= Decimal(str(denom.value)) * available
    
    return result


def send_invoice_email_async(purchase_id):
    """Send invoice email asynchronously in a background thread."""
    import threading
    import logging
    from django.core.mail import send_mail
    from django.conf import settings
    from .models import Purchase
    
    logger = logging.getLogger(__name__)
    
    def send_email():
        try:
            purchase = Purchase.objects.get(id=purchase_id)
            purchase_items = purchase.items.all()
            
            subject = f'Invoice for Purchase #{purchase.id}'
            
            message = f"""Invoice for Purchase #{purchase.id}

Customer Email: {purchase.customer_email}
Date: {purchase.created_at.strftime('%Y-%m-%d %H:%M:%S')}

Items:
"""
            for item in purchase_items:
                subtotal = item.get_subtotal()
                tax = item.get_tax_amount()
                total = item.get_total()
                message += f"\n{item.product.name} (ID: {item.product.product_id})"
                message += f"\n  Quantity: {item.quantity}"
                message += f"\n  Unit Price: {item.unit_price}"
                message += f"\n  Tax %: {item.tax_percentage}%"
                message += f"\n  Subtotal: {subtotal:.2f}"
                message += f"\n  Tax: {tax:.2f}"
                message += f"\n  Total: {total:.2f}\n"
            
            message += f"""
Summary:
Total price without tax: {purchase.total_amount:.2f}
Total tax payable: {purchase.total_tax:.2f}
Net price of the purchased item: {purchase.get_grand_total():.2f}
Rounded down value of the purchased items net price: {purchase.get_rounded_down_value():.2f}
Paid: {purchase.paid_amount:.2f}
Balance payable to the customer: {purchase.balance_amount:.2f}
"""
            
            if purchase.balance_denominations:
                message += "\nBalance Denominations:\n"
                for value, count in purchase.balance_denominations.items():
                    message += f"  {value}: {count}\n"
            
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL or 'noreply@billingsystem.com',
                [purchase.customer_email],
                fail_silently=False,
            )
        except Exception as e:
            logger.error(f"Error sending email for purchase {purchase_id}: {str(e)}")
    
    thread = threading.Thread(target=send_email)
    thread.daemon = True
    thread.start()

