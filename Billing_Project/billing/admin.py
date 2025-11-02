from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin, GroupAdmin as BaseGroupAdmin
from django.contrib.auth.models import User, Group
from django.urls import reverse
from django.utils.html import format_html
from .models import Product, Denomination, Purchase, PurchaseItem


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['product_id', 'name', 'available_stocks', 'price', 'tax_percentage', 'created_at', 'edit_actions']
    list_filter = ['created_at']
    search_fields = ['product_id', 'name']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Product Information', {
            'fields': ('product_id', 'name', 'available_stocks')
        }),
        ('Pricing', {
            'fields': ('price', 'tax_percentage')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def edit_actions(self, obj):
        if obj.pk:
            url = reverse('admin:billing_product_change', args=[obj.pk])
            return format_html('<a class="button" href="{}">Edit</a>', url)
        return "-"
    edit_actions.short_description = "Actions"


@admin.register(Denomination)
class DenominationAdmin(admin.ModelAdmin):
    list_display = ['value', 'count', 'created_at', 'updated_at', 'edit_actions']
    list_filter = ['created_at']
    search_fields = ['value']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-value']
    
    def edit_actions(self, obj):
        if obj.pk:
            url = reverse('admin:billing_denomination_change', args=[obj.pk])
            return format_html('<a class="button" href="{}">Edit</a>', url)
        return "-"
    edit_actions.short_description = "Actions"


class PurchaseItemInline(admin.TabularInline):
    model = PurchaseItem
    extra = 0
    readonly_fields = ['unit_price', 'tax_percentage', 'get_subtotal', 'get_tax_amount', 'get_total']
    fields = ['product', 'quantity', 'unit_price', 'tax_percentage', 'get_subtotal', 'get_tax_amount', 'get_total']
    can_delete = False
    fk_name = 'purchase'
    
    def get_subtotal(self, obj):
        if obj.id:
            return f"{obj.get_subtotal():.2f}"
        return "-"
    get_subtotal.short_description = "Subtotal"
    
    def get_tax_amount(self, obj):
        if obj.id:
            return f"{obj.get_tax_amount():.2f}"
        return "-"
    get_tax_amount.short_description = "Tax Amount"
    
    def get_total(self, obj):
        if obj.id:
            return f"{obj.get_total():.2f}"
        return "-"
    get_total.short_description = "Total"


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer_email', 'total_amount', 'total_tax', 'paid_amount', 'balance_amount', 'created_at', 'edit_actions']
    list_filter = ['created_at']
    search_fields = ['customer_email', 'id']
    # Calculated fields should remain readonly to maintain data integrity
    # Only customer_email and paid_amount can be edited for corrections
    readonly_fields = ['total_amount', 'total_tax', 'balance_amount', 'balance_denominations', 'created_at']
    inlines = [PurchaseItemInline]
    fieldsets = (
        ('Customer Information', {
            'fields': ('customer_email',),
            'description': 'Customer email can be edited to correct typos.'
        }),
        ('Payment Information', {
            'fields': ('paid_amount',),
            'description': 'Paid amount can be edited to correct payment errors. Note: Balance and denominations will need to be recalculated manually.'
        }),
        ('Calculated Amounts (Read-only)', {
            'fields': ('total_amount', 'total_tax', 'balance_amount'),
            'description': 'These amounts are calculated based on purchase items and cannot be edited directly.',
            'classes': ('collapse',)
        }),
        ('Balance Denominations (Read-only)', {
            'fields': ('balance_denominations',),
            'description': 'Balance denominations are calculated automatically and cannot be edited.',
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def edit_actions(self, obj):
        if obj.pk:
            url = reverse('admin:billing_purchase_change', args=[obj.pk])
            return format_html('<a class="button" href="{}">Edit</a>', url)
        return "-"
    edit_actions.short_description = "Actions"


# Unregister default User and Group admin
admin.site.unregister(User)
admin.site.unregister(Group)


# Register User with custom admin that includes edit actions
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    def get_list_display(self, request):
        display = list(super().get_list_display(request))
        display.append('edit_actions')
        return display
    
    def edit_actions(self, obj):
        if obj.pk:
            url = reverse('admin:auth_user_change', args=[obj.pk])
            return format_html('<a class="button" href="{}">Edit</a>', url)
        return "-"
    edit_actions.short_description = "Actions"


# Register Group with custom admin that includes edit actions
@admin.register(Group)
class GroupAdmin(BaseGroupAdmin):
    def get_list_display(self, request):
        display = list(super().get_list_display(request))
        display.append('edit_actions')
        return display
    
    def edit_actions(self, obj):
        if obj.pk:
            url = reverse('admin:auth_group_change', args=[obj.pk])
            return format_html('<a class="button" href="{}">Edit</a>', url)
        return "-"
    edit_actions.short_description = "Actions"
