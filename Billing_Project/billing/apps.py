from django.apps import AppConfig


class BillingConfig(AppConfig):
    """
    Application configuration for the billing app.
    """
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'billing'
    verbose_name = 'Billing'
