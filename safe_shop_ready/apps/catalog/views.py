from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from .models import Category, Product

def catalog_list(request):
    products = Product.objects.filter(is_active=True).select_related('category').prefetch_related('images')
    categories = Category.objects.all()
    
    q = request.GET.get('q', '')
    category_slug = request.GET.get('category', '')
    min_price = request.GET.get('min_price', '')
    max_price = request.GET.get('max_price', '')
    sort = request.GET.get('sort', '-created_at')

    if q:
        products = products.filter(Q(name__icontains=q) | Q(description__icontains=q))
    if category_slug:
        products = products.filter(category__slug=category_slug)
    if min_price:
        try: products = products.filter(price__gte=float(min_price))
        except: pass
    if max_price:
        try: products = products.filter(price__lte=float(max_price))
        except: pass

    sort_map = {
        'price': 'price', '-price': '-price',
        'name': 'name', '-created_at': '-created_at',
    }
    products = products.order_by(sort_map.get(sort, '-created_at'))

    # HTMX partial
    if request.headers.get('HX-Request'):
        return render(request, 'catalog/partials/product_list.html', {'products': products})

    return render(request, 'catalog/catalog.html', {
        'products': products, 'categories': categories,
        'q': q, 'category_slug': category_slug,
        'min_price': min_price, 'max_price': max_price, 'sort': sort,
    })

def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug)
    products = Product.objects.filter(category=category, is_active=True).prefetch_related('images')
    return render(request, 'catalog/catalog.html', {
        'products': products,
        'categories': Category.objects.all(),
        'current_category': category,
        'category_slug': slug,
    })

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    related = Product.objects.filter(category=product.category, is_active=True).exclude(pk=product.pk)[:4]
    return render(request, 'catalog/product_detail.html', {
        'product': product,
        'related': related,
        'specs': product.get_specs_list(),
    })
