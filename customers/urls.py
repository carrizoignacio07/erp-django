from django.urls import path

from . import views

app_name = "customers"

urlpatterns = [
    path('', views.customer_list, name='customer_list'),
    path('create/', views.customer_create, name='customer_create'),
    path('<int:pk>/edit/', views.customer_edit, name='customer_edit'),
    path('<int:pk>/delete/', views.customer_delete, name='customer_delete'),
    path('bulk-create/', views.customer_bulk_create, name='customer_bulk_create'),
    path('regions/', views.regions_by_country, name='regions_by_country'),
    path('bulk/template/', views.download_template_customers, name='download_template_customers')
]
