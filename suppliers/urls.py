from django.urls import path

from . import views

app_name = "suppliers"

urlpatterns = [
    path('', views.supplier_list, name='supplier_list'),
    path('create/', views.supplier_create, name='supplier_create'),
    path('<int:pk>/edit/', views.supplier_edit, name='supplier_edit'),
    path('<int:pk>/delete/', views.supplier_delete, name='supplier_delete'),
    path('bulk-create/', views.supplier_bulk_create, name='supplier_bulk_create'),
    path('regions/', views.regions_by_country, name='regions_by_country'),
    path('bulk/template/', views.download_template_suppliers, name='download_template_suppliers')
]
