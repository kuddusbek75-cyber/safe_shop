from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.conf import settings
from django.contrib import messages
from apps.catalog.models import Product, Category, ProductImage

OWNER_SESSION_KEY = 'is_shop_owner'

def owner_login(request):
    error = ''
    if request.method == 'POST':
        password = request.POST.get('password', '')
        if password == settings.SHOP_OWNER_PASSWORD:
            request.session[OWNER_SESSION_KEY] = True
            return redirect('shopowner:panel')
        else:
            error = 'Неверный пароль'
    return render(request, 'shopowner/login.html', {'error': error})

def owner_panel(request):
    if not request.session.get(OWNER_SESSION_KEY):
        return redirect('shopowner:login')
    products = Product.objects.select_related('category').prefetch_related('images').order_by('category__name', 'name')
    categories = Category.objects.all()
    cat_filter = request.GET.get('cat', '')
    search = request.GET.get('q', '')
    if cat_filter:
        products = products.filter(category__slug=cat_filter)
    if search:
        products = products.filter(name__icontains=search)
    return render(request, 'shopowner/panel.html', {
        'products': products,
        'categories': categories,
        'cat_filter': cat_filter,
        'search': search,
    })

def owner_logout(request):
    request.session.pop(OWNER_SESSION_KEY, None)
    return redirect('shopowner:login')

def product_add(request):
    if not request.session.get(OWNER_SESSION_KEY):
        return redirect('shopowner:login')
    categories = Category.objects.all()
    if request.method == 'POST':
        cat_id = request.POST.get('category')
        name = request.POST.get('name', '').strip()
        if not name or not cat_id:
            messages.error(request, 'Укажите название и категорию')
        else:
            cat = get_object_or_404(Category, pk=cat_id)
            product = Product.objects.create(
                category=cat,
                name=name,
                description=request.POST.get('description', ''),
                specs=request.POST.get('specs', ''),
                price=request.POST.get('price') or 0,
                old_price=request.POST.get('old_price') or None,
                stock=request.POST.get('stock') or 0,
                is_new='is_new' in request.POST,
                is_hit='is_hit' in request.POST,
                is_active='is_active' in request.POST,
            )
            imgs = request.FILES.getlist('images')
            for i, img in enumerate(imgs):
                ProductImage.objects.create(product=product, image=img, is_main=(i == 0), order=i)
            messages.success(request, f'Товар «{product.name}» добавлен')
            return redirect('shopowner:panel')
    return render(request, 'shopowner/product_form.html', {'categories': categories, 'action': 'add'})

def product_edit(request, pk):
    if not request.session.get(OWNER_SESSION_KEY):
        return redirect('shopowner:login')
    product = get_object_or_404(Product, pk=pk)
    categories = Category.objects.all()
    if request.method == 'POST':
        cat_id = request.POST.get('category')
        name = request.POST.get('name', '').strip()
        if name and cat_id:
            product.category = get_object_or_404(Category, pk=cat_id)
            product.name = name
            product.description = request.POST.get('description', '')
            product.specs = request.POST.get('specs', '')
            product.price = request.POST.get('price') or 0
            product.old_price = request.POST.get('old_price') or None
            product.stock = request.POST.get('stock') or 0
            product.is_new = 'is_new' in request.POST
            product.is_hit = 'is_hit' in request.POST
            product.is_active = 'is_active' in request.POST
            product.save()
            imgs = request.FILES.getlist('images')
            for i, img in enumerate(imgs):
                ProductImage.objects.create(product=product, image=img, order=product.images.count() + i)
            # delete selected images
            for img_pk in request.POST.getlist('delete_images'):
                ProductImage.objects.filter(pk=img_pk, product=product).delete()
            # set main image
            main_pk = request.POST.get('main_image')
            if main_pk:
                product.images.update(is_main=False)
                product.images.filter(pk=main_pk).update(is_main=True)
            messages.success(request, f'Товар «{product.name}» обновлён')
            return redirect('shopowner:panel')
    return render(request, 'shopowner/product_form.html', {
        'product': product,
        'categories': categories,
        'action': 'edit',
    })

def product_delete(request, pk):
    if not request.session.get(OWNER_SESSION_KEY):
        return redirect('shopowner:login')
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        name = product.name
        product.delete()
        messages.success(request, f'Товар «{name}» удалён')
        return redirect('shopowner:panel')
    return render(request, 'shopowner/product_confirm_delete.html', {'product': product})

def categories_view(request):
    if not request.session.get(OWNER_SESSION_KEY):
        return redirect('shopowner:login')
    categories = Category.objects.all()
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add':
            name = request.POST.get('name', '').strip()
            icon = request.POST.get('icon', '📦')
            if name:
                Category.objects.create(name=name, icon=icon)
                messages.success(request, f'Категория «{name}» добавлена')
        elif action == 'delete':
            cat_pk = request.POST.get('pk')
            cat = get_object_or_404(Category, pk=cat_pk)
            cat.delete()
            messages.success(request, 'Категория удалена')
        return redirect('shopowner:categories')
    return render(request, 'shopowner/categories.html', {'categories': categories})

@require_POST
def update_price(request, pk):
    if not request.session.get(OWNER_SESSION_KEY):
        return JsonResponse({'error': 'forbidden'}, status=403)
    product = get_object_or_404(Product, pk=pk)
    try:
        new_price = float(request.POST.get('price', ''))
        if new_price <= 0:
            raise ValueError
        product.price = new_price
        product.save()
        return JsonResponse({'ok': True, 'price': float(product.price)})
    except (ValueError, TypeError):
        return JsonResponse({'error': 'invalid price'}, status=400)

@require_POST
def toggle_active(request, pk):
    if not request.session.get(OWNER_SESSION_KEY):
        return JsonResponse({'error': 'forbidden'}, status=403)
    product = get_object_or_404(Product, pk=pk)
    product.is_active = not product.is_active
    product.save()
    return JsonResponse({'ok': True, 'is_active': product.is_active})
