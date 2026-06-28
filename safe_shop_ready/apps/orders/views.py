from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.conf import settings
import json
from .models import Order, OrderItem, TelegramSubscriber
from apps.cart.cart import Cart
from .telegram import notify_new_order, send_telegram

def checkout(request):
    cart = Cart(request)
    if not len(cart):
        return redirect('cart:detail')

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()
        comment = request.POST.get('comment', '').strip()

        if not name or not phone:
            messages.error(request, 'Заполните имя и телефон')
            return render(request, 'orders/checkout.html', {'cart': cart})

        order = Order.objects.create(
            name=name, phone=phone, address=address,
            comment=comment, total=cart.total
        )
        order_items = []
        for item in cart:
            oi = OrderItem.objects.create(
                order=order,
                product=item['product'],
                product_name=item['product'].name,
                price=item['price'],
                quantity=item['quantity'],
            )
            order_items.append(oi)

        cart.clear()

        # Отправляем в Telegram
        notify_new_order(order, order_items)

        return redirect('orders:success', pk=order.pk)

    return render(request, 'orders/checkout.html', {'cart': cart})

def order_success(request, pk):
    order = get_object_or_404(Order, pk=pk)
    return render(request, 'orders/success.html', {'order': order})

@csrf_exempt
def telegram_webhook(request):
    """Вебхук для Telegram бота — управление подписками"""
    if request.method != 'POST':
        return JsonResponse({'ok': False})

    try:
        data = json.loads(request.body)
    except Exception:
        return JsonResponse({'ok': False})

    message = data.get('message', {})
    chat_id = message.get('chat', {}).get('id')
    text = message.get('text', '').strip()
    username = message.get('from', {}).get('username', '')

    if not chat_id:
        return JsonResponse({'ok': True})

    bot_password = settings.TELEGRAM_BOT_PASSWORD

    if text == '/start':
        send_telegram(chat_id,
            "🔐 <b>Привет! Это бот магазина SAFE.</b>\n\n"
            "Для получения доступа введите специальный пароль:\n\n"
            "<code>/login ПАРОЛЬ</code>"
        )
    elif text.startswith('/login '):
        password = text[7:].strip()
        if password == bot_password:
            TelegramSubscriber.objects.get_or_create(
                chat_id=chat_id,
                defaults={'username': username}
            )
            send_telegram(chat_id,
                "✅ <b>Вы подключены!</b>\n\n"
                "Теперь вы будете получать уведомления о новых заказах."
            )
        else:
            send_telegram(chat_id, "❌ Неверный пароль. Попробуйте снова.")
    elif text == '/stop':
        TelegramSubscriber.objects.filter(chat_id=chat_id).delete()
        send_telegram(chat_id, "🔕 Вы отписались от уведомлений.")
    elif text == '/status':
        exists = TelegramSubscriber.objects.filter(chat_id=chat_id).exists()
        if exists:
            send_telegram(chat_id, "✅ Вы подключены и получаете уведомления.")
        else:
            send_telegram(chat_id, "❌ Вы не подключены. Введите /login ПАРОЛЬ")

    return JsonResponse({'ok': True})
