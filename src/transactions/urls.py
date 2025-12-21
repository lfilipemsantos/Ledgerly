from django.urls import path
from . import views

urlpatterns = [
    path('', views.main, name='main'),
    path('add_transaction/', views.add_transaction, name='add_transaction'),
    path('load_more_transactions/', views.load_more_transactions, name='load_more_transactions'),
    path('import_transactions_from_api/', views.import_transactions_from_api, name='import_transactions_from_api'),
    path("delete_transaction/<str:code>/", views.delete_transaction, name="delete_transaction"),
]