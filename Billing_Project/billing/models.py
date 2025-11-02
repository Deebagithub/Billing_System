from django.db import models
from django.db import transaction
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from decimal import Decimal
import math


class Product(models.Model):
    """
    Product model representing items available for purchase.
    Handles product information, pricing, stock management, and tax calculations.
    """
    name = models.CharField(max_length=200)
    product_id = models.CharField(max_length=50, unique=True, verbose_name="Product ID")
    available_stocks = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0)])
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    tax_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('0.00'))
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['product_id']
        verbose_name = "Product"
        verbose_name_plural = "Products"
        indexes = [
            models.Index(fields=['product_id']),
            models.Index(fields=['available_stocks']),
        ]
    
    def __str__(self):
        return f"{self.product_id} - {self.name}"
    
    def clean(self):
        """Model-level validation"""
        super().clean()
        if self.price < 0:
            raise ValidationError({'price': 'Price cannot be negative.'})
        if self.tax_percentage < 0 or self.tax_percentage > 100:
            raise ValidationError({'tax_percentage': 'Tax percentage must be between 0 and 100.'})
    
    def get_price_with_tax(self):
        """Calculate price including tax"""
        tax_amount = (self.price * self.tax_percentage) / 100
        return self.price + tax_amount
    
    def validate_stock_availability(self, quantity):
        """
        Validate if requested quantity is available in stock.
        
        Args:
            quantity (int): Requested quantity
            
        Returns:
            bool: True if stock is sufficient
            
        Raises:
            ValidationError: If stock is insufficient
        """
        if quantity <= 0:
            raise ValidationError(f"Quantity must be greater than 0.")
        if quantity > self.available_stocks:
            raise ValidationError(
                f"Insufficient stock for {self.name}. "
                f"Requested: {quantity}, Available: {self.available_stocks}"
            )
        return True
    
    def reduce_stock(self, quantity):
        """
        Reduce available stock by the specified quantity.
        
        Args:
            quantity (int): Quantity to reduce
            
        Returns:
            bool: True if successful
        """
        if self.validate_stock_availability(quantity):
            self.available_stocks -= quantity
            self.save(update_fields=['available_stocks', 'updated_at'])
            return True
        return False
    
    def calculate_item_totals(self, quantity):
        """
        Calculate subtotal, tax, and total for a given quantity.
        
        Args:
            quantity (int): Quantity of items
            
        Returns:
            dict: Dictionary with 'subtotal', 'tax', and 'total' keys
        """
        subtotal = self.price * quantity
        tax_amount = (subtotal * self.tax_percentage) / 100
        total = subtotal + tax_amount
        
        return {
            'subtotal': subtotal,
            'tax': tax_amount,
            'total': total
        }


class Denomination(models.Model):
    value = models.DecimalField(max_digits=10, decimal_places=2, unique=True, validators=[MinValueValidator(Decimal('0.01'))])
    count = models.PositiveIntegerField(default=0, verbose_name="Available Count")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-value']
        verbose_name = "Denomination"
        verbose_name_plural = "Denominations"
    
    def __str__(self):
        return f"{self.value} - Count: {self.count}"


class Purchase(models.Model):
    """
    Purchase model representing a customer transaction.
    Handles purchase creation, amount calculations, and balance management.
    """
    customer_email = models.EmailField()
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    total_tax = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2)
    balance_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    
    balance_denominations = models.JSONField(default=dict, blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Purchase"
        verbose_name_plural = "Purchases"
        indexes = [
            models.Index(fields=['customer_email']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f"Purchase #{self.id} - {self.customer_email} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"
    
    def clean(self):
        """Model-level validation"""
        super().clean()
        if self.paid_amount < 0:
            raise ValidationError({'paid_amount': 'Paid amount cannot be negative.'})
        if self.total_amount < 0:
            raise ValidationError({'total_amount': 'Total amount cannot be negative.'})
    
    def calculate_totals_from_items(self):
        """
        Calculate total_amount and total_tax from purchase items.
        Updates the model instance but does not save.
        
        Returns:
            dict: Dictionary with 'total_amount' and 'total_tax' keys
        """
        total = Decimal('0.00')
        total_tax = Decimal('0.00')
        
        for item in self.purchaseitem_set.all():
            item_subtotal = item.get_subtotal()
            item_tax = item.get_tax_amount()
            total += item_subtotal
            total_tax += item_tax
        
        self.total_amount = total
        self.total_tax = total_tax
        
        return {
            'total_amount': total,
            'total_tax': total_tax
        }
    
    def get_grand_total(self):
        """Get grand total (total + tax)"""
        return self.total_amount + self.total_tax
    
    def get_rounded_down_value(self):
        """Get rounded down value of the net price (grand total)"""
        grand_total = self.get_grand_total()
        return Decimal(math.floor(float(grand_total)))
    
    def calculate_balance(self):
        """
        Calculate balance amount based on rounded down grand total.
        Updates balance_amount but does not save.
        
        Returns:
            Decimal: Calculated balance amount
        """
        rounded_value = self.get_rounded_down_value()
        self.balance_amount = self.paid_amount - rounded_value
        return self.balance_amount
    
    def validate_payment(self):
        """
        Validate that paid amount is sufficient.
        
        Returns:
            bool: True if payment is valid
            
        Raises:
            ValidationError: If paid amount is insufficient
        """
        grand_total = self.get_grand_total()
        if self.paid_amount < grand_total:
            raise ValidationError(
                f"Paid amount ({self.paid_amount}) is less than grand total ({grand_total})."
            )
        return True
    
    @classmethod
    @transaction.atomic
    def create_with_items(cls, customer_email, paid_amount, product_data, balance_denominations=None):
        """
        Create a Purchase with PurchaseItems in a single atomic transaction.
        
        Args:
            customer_email (str): Customer email address
            paid_amount (Decimal): Amount paid by customer
            product_data (list): List of dicts with 'product' and 'quantity' keys
            balance_denominations (dict, optional): Balance denominations to assign
            
        Returns:
            Purchase: Created purchase instance
            
        Raises:
            ValidationError: If validation fails
        """
        # Validate product data and check stock availability
        validated_items = []
        total_amount = Decimal('0.00')
        total_tax = Decimal('0.00')
        
        for item_data in product_data:
            product = item_data['product']
            quantity = item_data['quantity']
            
            # Validate stock availability
            product.validate_stock_availability(quantity)
            
            # Calculate item totals
            item_totals = product.calculate_item_totals(quantity)
            total_amount += item_totals['subtotal']
            total_tax += item_totals['tax']
            
            validated_items.append({
                'product': product,
                'quantity': quantity,
                'unit_price': product.price,
                'tax_percentage': product.tax_percentage
            })
        
        # Create purchase instance
        purchase = cls(
            customer_email=customer_email,
            total_amount=total_amount,
            total_tax=total_tax,
            paid_amount=paid_amount
        )
        
        # Validate payment
        purchase.validate_payment()
        
        # Calculate balance
        purchase.calculate_balance()
        
        if balance_denominations:
            purchase.balance_denominations = balance_denominations
        
        # Save purchase first to get ID
        purchase.save()
        
        # Create purchase items and reduce stock
        for item_data in validated_items:
            PurchaseItem.objects.create(
                purchase=purchase,
                product=item_data['product'],
                quantity=item_data['quantity'],
                unit_price=item_data['unit_price'],
                tax_percentage=item_data['tax_percentage']
            )
            # Reduce stock
            item_data['product'].reduce_stock(item_data['quantity'])
        
        return purchase


class PurchaseItem(models.Model):
    """
    PurchaseItem model representing individual items in a purchase.
    Stores product details at time of purchase and calculates item totals.
    """
    purchase = models.ForeignKey(Purchase, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='purchase_items')
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    tax_percentage = models.DecimalField(max_digits=5, decimal_places=2)
    
    class Meta:
        verbose_name = "Purchase Item"
        verbose_name_plural = "Purchase Items"
        indexes = [
            models.Index(fields=['purchase']),
            models.Index(fields=['product']),
        ]
    
    def __str__(self):
        return f"{self.product.name} x {self.quantity}"
    
    def get_subtotal(self):
        """Calculate subtotal for this item (price * quantity)"""
        return self.unit_price * self.quantity
    
    def get_tax_amount(self):
        """Calculate tax amount for this item"""
        subtotal = self.get_subtotal()
        return (subtotal * self.tax_percentage) / 100
    
    def get_total(self):
        """Calculate total for this item including tax"""
        return self.get_subtotal() + self.get_tax_amount()
