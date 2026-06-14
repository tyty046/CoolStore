from django.db import models

# Create your models here.

class Category(models.Model):
    name = models.CharField(max_length=100)
    sku = models.IntegerField(primary_key=True)
    def __str__(self):
        return self.name+'('+str(self.sku)+')'

class Goods(models.Model):
    sku = models.IntegerField(primary_key=True)
    name = models.CharField(max_length=100)
    category= models.ForeignKey(Category, on_delete=models.CASCADE, default=0)
    def __str__(self):
        return self.name+'('+str(self.sku)+')'
