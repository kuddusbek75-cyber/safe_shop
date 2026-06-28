from django.shortcuts import render
from apps.catalog.models import Category, Product

def home(request):
    categories = Category.objects.all()
    new_products = Product.objects.filter(is_active=True, is_new=True).prefetch_related('images')[:8]
    hit_products = Product.objects.filter(is_active=True, is_hit=True).prefetch_related('images')[:8]
    all_products = Product.objects.filter(is_active=True).prefetch_related('images')[:8]
    return render(request, 'core/home.html', {
        'categories': categories,
        'new_products': new_products,
        'hit_products': hit_products,
        'all_products': all_products if not (new_products or hit_products) else [],
    })
