#!/usr/bin/env python
"""
Запускать ОДИН РАЗ после того как сайт опубликован в интернете:
  python setup_webhook.py https://ВАШ_ДОМЕН.com
"""
import sys, os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()

from apps.orders.telegram import set_webhook

if len(sys.argv) < 2:
    print("Использование: python setup_webhook.py https://ВАШ_ДОМЕН.com")
    sys.exit(1)

domain = sys.argv[1]
ok = set_webhook(domain)
if ok:
    print(f"✅ Вебхук успешно установлен! Бот будет получать сообщения.")
else:
    print("❌ Ошибка установки вебхука. Проверьте токен и домен.")
