from django.db import models
from django.utils.text import slugify
import uuid

class Category(models.Model):
    name = models.CharField('Название', max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    icon = models.CharField('Иконка (emoji)', max_length=10, default='📦')
    order = models.PositiveIntegerField('Порядок', default=0)

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['order', 'name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True) or str(uuid.uuid4())[:8]
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('catalog:category', kwargs={'slug': self.slug})


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products', verbose_name='Категория')
    name = models.CharField('Название', max_length=300)
    slug = models.SlugField(unique=True, blank=True, max_length=350)
    description = models.TextField('Описание', blank=True)
    specs = models.TextField('Характеристики', blank=True, help_text='Каждая строка: Ключ: Значение')
    price = models.DecimalField('Цена', max_digits=12, decimal_places=2)
    old_price = models.DecimalField('Старая цена', max_digits=12, decimal_places=2, null=True, blank=True)
    stock = models.PositiveIntegerField('Остаток', default=0)
    is_new = models.BooleanField('Новинка', default=False)
    is_hit = models.BooleanField('Хит продаж', default=False)
    is_active = models.BooleanField('Активен', default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name, allow_unicode=True) or str(uuid.uuid4())[:8]
            self.slug = base
            n = 1
            while Product.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
                self.slug = f"{base}-{n}"
                n += 1
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('catalog:product', kwargs={'slug': self.slug})

    @property
    def discount_percent(self):
        if self.old_price and self.old_price > self.price:
            return int((1 - self.price / self.old_price) * 100)
        return None

    @property
    def main_image(self):
        img = self.images.filter(is_main=True).first()
        if not img:
            img = self.images.first()
        return img

    def get_specs_list(self):
        result = []
        for line in self.specs.splitlines():
            if ':' in line:
                k, v = line.split(':', 1)
                result.append((k.strip(), v.strip()))
        return result


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images', verbose_name='Товар')
    image = models.ImageField('Изображение', upload_to='products/')
    is_main = models.BooleanField('Главное', default=False)
    order = models.PositiveIntegerField('Порядок', default=0)

    class Meta:
        verbose_name = 'Фото товара'
        verbose_name_plural = 'Фото товаров'
        ordering = ['-is_main', 'order']

    def __str__(self):
        return f"{self.product.name} - фото {self.pk}"
