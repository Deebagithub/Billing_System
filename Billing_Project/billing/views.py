from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.core.exceptions import ValidationError
from decimal import Decimal

from .models import Product, Denomination, Purchase
from .utils import calculate_balance_denominations, send_invoice_email_async


def index(request):
    """Home page - redirects to billing page"""
    return redirect('billing:create_bill')


def create_bill(request):
    """Page 1: Billing calculation page with form to add products"""
    products = Product.objects.all().order_by('product_id')
    # Exclude 0.25, 0.50, and 1000 denominations
    excluded_values = [Decimal('0.25'), Decimal('0.50'), Decimal('1000.00')]
    denominations = Denomination.objects.exclude(value__in=excluded_values).order_by('-value')
    
    context = {
        'products': products,
        'denominations': denominations,
    }
    return render(request, 'billing/create_bill.html', context)


@require_http_methods(["POST"])
def generate_bill(request):
    """
    Handle bill generation POST request.
    This view focuses on HTTP request handling and delegates business logic to models.
    """
    try:
        # Extract and validate form data
        customer_email = request.POST.get('customer_email', '').strip()
        paid_amount_str = request.POST.get('paid_amount', '0')
        
        # Validate customer email
        if not customer_email:
            messages.error(request, "Customer email is required.")
            return redirect('billing:create_bill')
        
        # Parse paid amount
        try:
            paid_amount = Decimal(paid_amount_str)
        except (ValueError, TypeError):
            paid_amount = Decimal('0.00')
        
        # Calculate paid amount from customer denomination entries
        # Exclude 0.25, 0.50, and 1000 denominations
        excluded_values = [Decimal('0.25'), Decimal('0.50'), Decimal('1000.00')]
        denominations = Denomination.objects.exclude(value__in=excluded_values).order_by('-value')
        calculated_paid = Decimal('0.00')
        customer_denomination_data = {}
        
        for denom in denominations:
            count = request.POST.get(f'customer_denomination_{denom.value}', '0')
            try:
                count_int = int(count)
                if count_int > 0:
                    customer_denomination_data[str(denom.value)] = count_int
                    calculated_paid += Decimal(str(denom.value)) * count_int
            except (ValueError, TypeError):
                pass
        
        # Use calculated amount if provided, otherwise use the form field
        if calculated_paid > 0:
            paid_amount = calculated_paid
        
        if paid_amount <= 0:
            messages.error(request, "Please enter customer denominations or paid amount must be greater than 0.")
            return redirect('billing:create_bill')
        
        # Extract product data from form
        product_ids = request.POST.getlist('product_id[]')
        quantities = request.POST.getlist('quantity[]')
        
        if not product_ids or not quantities:
            messages.error(request, "Please add at least one product.")
            return redirect('billing:create_bill')
        
        # Build product data list
        product_data = []
        for product_id, quantity in zip(product_ids, quantities):
            if not product_id or not quantity:
                continue
            
            try:
                product = Product.objects.get(product_id=product_id)
                qty = int(quantity)
                
                if qty <= 0:
                    messages.error(request, f"Quantity for {product.name} must be greater than 0.")
                    return redirect('billing:create_bill')
                
                product_data.append({
                    'product': product,
                    'quantity': qty
                })
            except Product.DoesNotExist:
                messages.error(request, f"Product with ID {product_id} not found.")
                return redirect('billing:create_bill')
            except ValueError:
                messages.error(request, f"Invalid quantity for product {product_id}.")
                return redirect('billing:create_bill')
        
        if not product_data:
            messages.error(request, "No valid products to add.")
            return redirect('billing:create_bill')
        
        # Calculate balance denominations before creating purchase
        # (We need to estimate balance from grand total)
        # This is an approximation - actual balance will be calculated in model
        estimated_grand_total = sum(
            item['product'].calculate_item_totals(item['quantity'])['total']
            for item in product_data
        )
        estimated_rounded = Decimal(int(float(estimated_grand_total)))
        estimated_balance = paid_amount - estimated_rounded
        balance_denominations = calculate_balance_denominations(estimated_balance)
        
        # Create purchase using model method (handles all business logic)
        try:
            purchase = Purchase.create_with_items(
                customer_email=customer_email,
                paid_amount=paid_amount,
                product_data=product_data,
                balance_denominations=balance_denominations
            )
        except ValidationError as e:
            # Handle model validation errors
            error_message = str(e) if hasattr(e, 'message') else ' '.join(e.messages) if hasattr(e, 'messages') else str(e)
            messages.error(request, f"Validation error: {error_message}")
            return redirect('billing:create_bill')
        
        # Update shop denominations with customer payment
        for denom_value_str, count in customer_denomination_data.items():
            try:
                denom_value = Decimal(denom_value_str)
                denomination = Denomination.objects.get(value=denom_value)
                denomination.count += count
                denomination.save(update_fields=['count', 'updated_at'])
            except Denomination.DoesNotExist:
                pass
        
        # Recalculate and update balance denominations with actual balance
        actual_balance = purchase.balance_amount
        actual_balance_denominations = calculate_balance_denominations(actual_balance)
        purchase.balance_denominations = actual_balance_denominations
        purchase.save(update_fields=['balance_denominations'])
        
        # Send invoice email asynchronously
        send_invoice_email_async(purchase.id)
        
        messages.success(request, "Bill generated successfully!")
        return redirect('billing:view_invoice', purchase_id=purchase.id)
    
    except Exception as e:
        messages.error(request, f"Error generating bill: {str(e)}")
        return redirect('billing:create_bill')


def view_invoice(request, purchase_id):
    """
    Page 2: Display invoice with calculations and denomination balance.
    View delegates data preparation to model methods.
    """
    purchase = get_object_or_404(Purchase, id=purchase_id)
    purchase_items = purchase.items.all()
    
    balance_denominations = purchase.balance_denominations or {}
    denomination_details = [
        {
            'value': value_str,
            'count': count,
            'subtotal': Decimal(value_str) * count
        }
        for value_str, count in balance_denominations.items()
    ]
    
    context = {
        'purchase': purchase,
        'purchase_items': purchase_items,
        'balance_denominations': balance_denominations,
        'denomination_details': denomination_details,
    }
    return render(request, 'billing/view_invoice.html', context)


def view_previous_purchases(request):
    """View all previous purchases by customer"""
    customer_email = request.GET.get('customer_email', '').strip()
    purchases = None
    
    if customer_email:
        purchases = Purchase.objects.filter(customer_email=customer_email).order_by('-created_at')
    
    context = {
        'customer_email': customer_email,
        'purchases': purchases,
    }
    return render(request, 'billing/view_purchases.html', context)


def purchase_detail(request, purchase_id):
    """
    View details of a specific purchase.
    View delegates data preparation to model methods.
    """
    purchase = get_object_or_404(Purchase, id=purchase_id)
    purchase_items = purchase.items.all()
    
    balance_denominations = purchase.balance_denominations or {}
    denomination_details = [
        {
            'value': value_str,
            'count': count,
            'subtotal': Decimal(value_str) * count
        }
        for value_str, count in balance_denominations.items()
    ]
    
    context = {
        'purchase': purchase,
        'purchase_items': purchase_items,
        'balance_denominations': balance_denominations,
        'denomination_details': denomination_details,
    }
    return render(request, 'billing/purchase_detail.html', context)


def get_product_info(request, product_id):
    """API endpoint to get product information"""
    try:
        product = Product.objects.get(product_id=product_id)
        return JsonResponse({
            'success': True,
            'product': {
                'id': product.id,
                'product_id': product.product_id,
                'name': product.name,
                'price': str(product.price),
                'tax_percentage': str(product.tax_percentage),
                'available_stocks': product.available_stocks,
            }
        })
    except Product.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Product not found'
        }, status=404)
