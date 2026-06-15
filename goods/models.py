from datetime import timezone
import datetime
from django.db import models
from django.utils.text import slugify
# Create your models here.
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.core.validators import MinValueValidator, MaxValueValidator
from django.urls import reverse


class Category(models.Model):
    external_id = models.CharField(max_length=50, unique=True, blank=True, null=True)
    name = models.CharField(max_length=100, unique=True, default='')
    slug = models.SlugField(max_length=100, unique=True,default=slugify(name), blank=True)
    image = models.ImageField(upload_to='goods/media', blank=True, null=True)
    parent_category = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='children'
    )
    description = models.TextField(blank=True)
    show_on_main = models.BooleanField(
        default=False,
        verbose_name="Показывать в каталоге (на главной странице категорий)"
    )

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('category_products', args=[self.slug])

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.core.validators import MinValueValidator, MaxValueValidator


class Goods(models.Model):
    # ----- Связи -----
    category = models.ForeignKey(
        'Category',
        on_delete=models.CASCADE,
        related_name='goods',
        verbose_name='Категория'
    )
    in_stock = models.BooleanField(default=True, verbose_name="В наличии")

    # ----- Идентификация -----
    external_id = models.CharField(
        max_length=50,
        unique=True,
        blank=True,
        null=True,
        verbose_name='Внешний ID (из API)'
    )
    sku = models.CharField(
        max_length=100,
        unique=True,
        blank=True,
        verbose_name='Артикул'
    )

    # ----- Основная информация -----
    name = models.CharField(
        max_length=200,
        verbose_name='Название товара'
    )
    slug = models.SlugField(
        max_length=200,
        unique=True,
        blank=True,
        verbose_name='URL-метка'
    )
    description = models.TextField(
        verbose_name='Полное описание'
    )
    short_description = models.TextField(
        max_length=500,
        blank=True,
        verbose_name='Краткое описание (для карточек)'
    )

    # ----- Цены и остатки -----
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name='Цена'
    )
    old_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name='Старая цена (для скидки)'
    )
    stock = models.PositiveIntegerField(
        default=0,
        verbose_name='Количество на складе'
    )

    # ----- Изображения -----
    image = models.ImageField(
        upload_to='goods/media',
        blank=True,
        verbose_name='Главное изображение'
    )
    # Дополнительные изображения (через отдельную модель, опционально)

    # ----- Атрибуты/характеристики (можно хранить JSON) -----
    attributes = models.JSONField(
        default=dict,
        blank=True,
        verbose_name='Характеристики (JSON)'
    )

    # ----- Статусы -----
    is_active = models.BooleanField(
        default=True,
        verbose_name='Активен'
    )
    is_new = models.BooleanField(
        default=False,
        verbose_name='Новинка'
    )
    is_bestseller = models.BooleanField(
        default=False,
        verbose_name='Хит продаж'
    )

    # ----- Даты -----
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания',

    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления',

    )

    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['category', '-created_at']),
            models.Index(fields=['slug']),
            models.Index(fields=['is_active', 'price']),
        ]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        # Автоматическое создание slug из названия, если не задан
        if not self.slug:
            base_slug = slugify(self.name)
            unique_slug = base_slug
            counter = 1
            while Goods.objects.filter(slug=unique_slug).exists():
                unique_slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = unique_slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('product_detail', args=[self.slug])

    @property
    def final_price(self):
        """Цена со скидкой, если есть old_price"""
        return self.old_price if self.old_price else self.price

    @property
    def in_stock(self):
        return self.stock > 0
