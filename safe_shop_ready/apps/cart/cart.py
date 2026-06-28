from apps.catalog.models import Product
from decimal import Decimal

CART_SESSION_KEY = 'cart'

class Cart:
    def __init__(self, request):
        self.session = request.session
        self.cart = self.session.setdefault(CART_SESSION_KEY, {})

    def _save(self):
        self.session.modified = True

    def add(self, product, quantity=1):
        pid = str(product.pk)
        if pid not in self.cart:
            self.cart[pid] = {'quantity': 0, 'price': str(product.price)}
        self.cart[pid]['quantity'] += quantity
        self._save()

    def remove(self, product_id):
        pid = str(product_id)
        if pid in self.cart:
            del self.cart[pid]
            self._save()

    def update(self, product_id, quantity):
        pid = str(product_id)
        if pid in self.cart:
            if quantity <= 0:
                self.remove(product_id)
            else:
                self.cart[pid]['quantity'] = quantity
                self._save()

    def clear(self):
        self.session[CART_SESSION_KEY] = {}
        self.session.modified = True
        self.cart = self.session[CART_SESSION_KEY]

    def __iter__(self):
        pids = self.cart.keys()
        products = Product.objects.filter(pk__in=pids)
        cart = dict(self.cart)
        for product in products:
            item = cart[str(product.pk)]
            item['product'] = product
            item['price'] = Decimal(item['price'])
            item['subtotal'] = item['price'] * item['quantity']
            yield item

    def __len__(self):
        return sum(i['quantity'] for i in self.cart.values())

    @property
    def total(self):
        return sum(Decimal(i['price']) * i['quantity'] for i in self.cart.values())
