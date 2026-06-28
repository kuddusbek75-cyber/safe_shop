import urllib.request
import urllib.parse
import json
import ssl

OWNER_CHAT_ID = '8130952764'

# SSL контекст для Windows (обходит ошибку certificate verify failed)
def _ssl_ctx():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return ctx

def send_telegram(chat_id, text, token=None):
    if token is None:
        from django.conf import settings
        token = getattr(settings, 'TELEGRAM_BOT_TOKEN', '')
    if not token:
        return False
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = urllib.parse.urlencode({
        'chat_id': chat_id,
        'text': text,
        'parse_mode': 'HTML'
    }).encode('utf-8')
    try:
        req = urllib.request.Request(url, data=data)
        urllib.request.urlopen(req, timeout=5, context=_ssl_ctx())
        return True
    except Exception as e:
        print(f"Telegram error: {e}")
        return False

def set_webhook(domain):
    from django.conf import settings
    token = getattr(settings, 'TELEGRAM_BOT_TOKEN', '')
    if not token:
        return False
    webhook_url = f"{domain.rstrip('/')}/orders/telegram/webhook/"
    url = f"https://api.telegram.org/bot{token}/setWebhook"
    data = urllib.parse.urlencode({'url': webhook_url}).encode('utf-8')
    try:
        req = urllib.request.Request(url, data=data)
        resp = urllib.request.urlopen(req, timeout=10, context=_ssl_ctx())
        result = json.loads(resp.read())
        print(f"Webhook set: {result}")
        return result.get('ok', False)
    except Exception as e:
        print(f"Webhook error: {e}")
        return False

def notify_new_order(order, items):
    from django.conf import settings
    from apps.orders.models import TelegramSubscriber
    token = getattr(settings, 'TELEGRAM_BOT_TOKEN', '')
    if not token:
        return

    items_text = ''
    for item in items:
        items_text += f"  • {item.product_name} ×{item.quantity} — {int(item.price * item.quantity)} сом\n"

    text = (
        f"🛒 <b>НОВЫЙ ЗАКАЗ #{order.pk}</b>\n\n"
        f"👤 <b>Клиент:</b> {order.name}\n"
        f"📞 <b>Телефон:</b> {order.phone}\n"
        f"📍 <b>Адрес:</b> {order.address or 'не указан'}\n"
        f"💬 <b>Комментарий:</b> {order.comment or 'нет'}\n\n"
        f"📦 <b>Товары:</b>\n{items_text}\n"
        f"💰 <b>Итого: {int(order.total)} сом</b>"
    )

    send_telegram(OWNER_CHAT_ID, text, token)

    for sub in TelegramSubscriber.objects.all():
        if str(sub.chat_id) != str(OWNER_CHAT_ID):
            send_telegram(sub.chat_id, text, token)
