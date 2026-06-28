from django.urls import path
from . import views

app_name = 'shopowner'
urlpatterns = [
    path('', views.owner_login, name='login'),
    path('panel/', views.owner_panel, name='panel'),
    path('logout/', views.owner_logout, name='logout'),
    path('product/add/', views.product_add, name='product_add'),
    path('product/<int:pk>/edit/', views.product_edit, name='product_edit'),
    path('product/<int:pk>/delete/', views.product_delete, name='product_delete'),
    path('categories/', views.categories_view, name='categories'),
    path('update-price/<int:pk>/', views.update_price, name='update_price'),
    path('toggle-active/<int:pk>/', views.toggle_active, name='toggle_active'),
]
