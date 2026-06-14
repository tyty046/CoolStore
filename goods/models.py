from django.db import models
from django.utils.text import slugify
# Create your models here.

from django.urls import reverse


class Category(models.Model):
    external_id = models.CharField(max_length=50, unique=True, blank=True, null=True)
    name = models.CharField(max_length=100, unique=True, default='')
    slug = models.SlugField(max_length=100, unique=True,default='', blank=True)
    image = models.ImageField(upload_to='goods/media', blank=True, null=True)
    parent_category = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='children'
    )
    description = models.TextField(blank=True)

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



class Goods(models.Model):
    sku = models.IntegerField(primary_key=True)
    name = models.CharField(max_length=100)
    category= models.ForeignKey(Category, on_delete=models.CASCADE, default=0)
    def __str__(self):
        return self.name+'('+str(self.sku)+')'
