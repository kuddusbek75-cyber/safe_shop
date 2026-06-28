from django.shortcuts import get_object_or_404, render
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from apps.catalog.models import Product
from .cart import Cart

def cart_detail(request):
    cart = Cart(request)
    return render(request, 'cart/cart.html', {'cart': cart})

@require_POST
def cart_add(request, pk):
    cart = Cart(request)
    product = get_object_or_404(Product, pk=pk)
    quantity = int(request.POST.get('quantity', 1))
    cart.add(product, quantity)
    return JsonResponse({'count': len(cart), 'total': str(cart.total), 'status': 'ok'})

@require_POST
def cart_remove(request, pk):
    cart = Cart(request)
    cart.remove(pk)
    return JsonResponse({'count': len(cart), 'total': str(cart.total), 'status': 'ok'})

@require_POST
def cart_update(request, pk):
    cart = Cart(request)
    quantity = int(request.POST.get('quantity', 1))
    cart.update(pk, quantity)
    return JsonResponse({'count': len(cart), 'total': str(cart.total), 'status': 'ok'})

@require_POST
def cart_clear(request):
    Cart(request).clear()
    return JsonResponse({'count': 0, 'total': '0', 'status': 'ok'})
