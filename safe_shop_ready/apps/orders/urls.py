from django.urls import path
from . import views

app_name = 'orders'
urlpatterns = [
    path('checkout/', views.checkout, name='checkout'),
    path('success/<int:pk>/', views.order_success, name='success'),
    path('telegram/webhook/', views.telegram_webhook, name='telegram_webhook'),
]
