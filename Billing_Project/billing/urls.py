from django.urls import path
from . import views

app_name = 'billing'

urlpatterns = [
    path('', views.index, name='index'),
    path('create-bill/', views.create_bill, name='create_bill'),
    path('generate-bill/', views.generate_bill, name='generate_bill'),
    path('invoice/<int:purchase_id>/', views.view_invoice, name='view_invoice'),
    path('previous-purchases/', views.view_previous_purchases, name='view_previous_purchases'),
    path('purchase/<int:purchase_id>/', views.purchase_detail, name='purchase_detail'),
    path('api/product/<str:product_id>/', views.get_product_info, name='get_product_info'),
]

