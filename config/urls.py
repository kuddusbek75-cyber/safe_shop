from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

admin.site.site_header = '🛡️ SAFE Shop — Администрирование'
admin.site.site_title = 'SAFE Admin'
admin.site.index_title = 'Панель управления'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.core.urls')),
    path('catalog/', include('apps.catalog.urls')),
    path('cart/', include('apps.cart.urls')),
    path('orders/', include('apps.orders.urls')),
    path('owner/', include('apps.shopowner.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
